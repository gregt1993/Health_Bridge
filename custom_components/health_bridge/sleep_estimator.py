"""Live sleep estimate for Health Bridge (experimental test entity).

Pure Python (no Home Assistant imports) so the exact same code can be replayed
against recorder history offline. Home Assistant glue lives in __init__.py,
sensor.py and binary_sensor.py.

On every live sync, backfill commit, or Phone Assistant push, the integration
feeds the new datapoints in and calls ``evaluate(now)``. Nothing runs between
syncs. Inputs are never-sleep data only: heart rate, resting heart rate, the
cumulative movement counters, Phone Assistant usage counters, and sync timing.
The model is a logistic regression fitted on 30 nights against Apple Watch sleep
data; ``usual bedtime`` is learned from this estimator's own past switches.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, tzinfo
from typing import Any

ON_THRESHOLD = 0.50     # switch to asleep at/above
OFF_THRESHOLD = 0.40    # switch back to awake at/below
CAP_MIN = 240.0         # "minutes since" features saturate at 4 h
BUFFER_S = 8 * 3600     # rolling data window kept in memory
NIGHT_START_H = 18      # nights are keyed 18:00 -> 18:00 local
DEFAULT_ON_M = 330.0    # 23:30 as minutes after 18:00
DEFAULT_OFF_M = 790.0   # 07:10
HISTORY_NIGHTS = 7
MIN_HISTORY = 2
ONSET_BACKDATE_CAP_M = 120.0
ONSET_LATENCY_M = 10.0

STEP_MIN = 5.0
KCAL_MIN = 1.5
MOVEMENT_METRICS = ("steps", "active_calories", "stand_time", "flights_climbed", "exercise_time")
PHONE_INC_MAX = 60.0

# Logistic regression fitted 2026-11-29 on 30 nights (2,925 sync samples) against
# Apple Watch sleep. "phone" uses Phone Assistant usage; "no_phone" does not.
# Each: per-feature mean/sd for standardising, then weights with the bias last.
WEIGHTS: dict[str, dict[str, list]] = {
    "phone": {
        "mean": [3.25401, 3.44775, 2.75425, 0.391795, 0.308034, 0.847829, 9.34371, 0.922735, 0.491675, 6.58359, 0.0941624, 0.0582741, 3.58303, 3.40049, 0.104163, 0.307692],
        "sd": [2.08485, 1.4737, 1.25438, 0.488152, 0.461682, 1.32438, 11.8798, 0.267012, 12.3463, 2.99988, 0.751981, 0.649819, 5.40197, 5.63478, 0.587348, 0.461539],
        "w": [0.259541, 0.256576, 0.212631, -0.333749, -0.187621, 0.327755, -0.288395, 0.058447, -0.0500288, -0.0926516, 0.344185, 0.333889, -0.0294802, 0.0683397, 0.571906, 0.677042, -2.33766],
    },
    "no_phone": {
        "mean": [3.44775, 2.75425, 0.308034, 1.18251, 9.34371, 0.922735, 0.491675, 6.58359, 0.0941624, 0.0582741, 3.61716, 3.40734, 0.103938, 0.313162],
        "sd": [1.4737, 1.25438, 0.461682, 1.37665, 11.8798, 0.267012, 12.3463, 2.99988, 0.751981, 0.649819, 5.39352, 5.63202, 0.587801, 0.463781],
        "w": [0.287692, 0.204588, -0.187502, 0.246499, -0.302115, 0.105242, -0.0430725, -0.25698, 0.327441, 0.428509, -0.00238168, 0.0208794, 0.627596, 0.778426, -2.35554],
    },
}


def _median(values: list[float]) -> float:
    s = sorted(values)
    n = len(s)
    if n == 0:
        return float("nan")
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


class SleepEstimator:
    """Per-user live estimator. All times are POSIX seconds (UTC)."""

    def __init__(self, tz: tzinfo, weights: dict | None = None) -> None:
        self.tz = tz
        self.weights = weights if weights is not None else WEIGHTS
        self.hr: list[tuple[float, float, float]] = []          # (sample_t, bpm, arrival)
        self.counters: dict[str, dict[float, float]] = {m: {} for m in MOVEMENT_METRICS}
        self.phone: dict[str, list[tuple[float, float]]] = {}    # item -> [(t, minutes_today)]
        self.syncs: list[float] = []
        self.rhr: list[tuple[float, float]] = []                 # (arrival, bpm)
        self.state = "awake"
        self.since: float | None = None
        self.onset_estimate: float | None = None
        self.nights: dict[str, list[float | None]] = {}          # night key -> [onset_m, wake_m]
        self.last_eval: dict[str, Any] = {}

    # ------------------------------------------------------------------ input
    def add_hr(self, t: float, bpm: float, arrival: float) -> None:
        self.hr.append((t, float(bpm), arrival))

    def add_counter(self, metric: str, t: float, value: float) -> None:
        if metric in self.counters:
            self.counters[metric][t] = float(value)

    def add_resting_hr(self, bpm: float, arrival: float) -> None:
        self.rhr.append((arrival, float(bpm)))

    def add_phone(self, item: str, t: float, minutes_today: float) -> None:
        self.phone.setdefault(item, []).append((t, float(minutes_today)))

    def add_sync(self, t: float) -> None:
        if not self.syncs or t - self.syncs[-1] > 30:
            self.syncs.append(t)

    # -------------------------------------------------------------- helpers
    def _local(self, t: float) -> datetime:
        return datetime.fromtimestamp(t, self.tz)

    def _night_start(self, t: float) -> float:
        lt = self._local(t)
        start = lt.replace(hour=NIGHT_START_H, minute=0, second=0, microsecond=0)
        if lt < start:
            start -= timedelta(days=1)
        return start.timestamp()

    def _night_key(self, t: float) -> str:
        return self._local(self._night_start(t)).date().isoformat()

    def _increments(self, points: list[tuple[float, float]]):
        """Positive same-local-day increases of a cumulative daily counter."""
        out = []
        prev = prev_day = None
        for t, v in sorted(points):
            day = self._local(t).date()
            if prev is not None and day == prev_day and v > prev:
                out.append((t, v - prev))
            prev, prev_day = v, day
        return out

    def _prune(self, now: float) -> None:
        cut = now - BUFFER_S
        self.hr = [x for x in self.hr if x[0] >= cut]
        self.syncs = [s for s in self.syncs if s >= cut]
        self.rhr = self.rhr[-5:]
        for m, pts in self.counters.items():
            keep = sorted(pts.items())
            older = [p for p in keep if p[0] < cut]
            newer = [p for p in keep if p[0] >= cut]
            self.counters[m] = dict(older[-1:] + newer)   # keep one predecessor for increments
        for k, pts in list(self.phone.items()):
            older = [p for p in pts if p[0] < cut]
            self.phone[k] = older[-1:] + [p for p in pts if p[0] >= cut]
        keys = sorted(self.nights)[-(HISTORY_NIGHTS + 2):]
        self.nights = {k: self.nights[k] for k in keys}

    def has_phone(self, now: float) -> bool:
        return any(pts and now - pts[-1][0] < 36 * 3600 for pts in self.phone.values())

    def usual(self, now: float) -> tuple[float, float]:
        key = self._night_key(now)
        prev = [v for k, v in sorted(self.nights.items()) if k < key and v[0] is not None and v[1] is not None]
        prev = prev[-HISTORY_NIGHTS:]
        if len(prev) < MIN_HISTORY:
            return DEFAULT_ON_M, DEFAULT_OFF_M
        return _median([p[0] for p in prev]), _median([p[1] for p in prev])

    # ------------------------------------------------------------- features
    def features(self, T: float, with_phone: bool) -> tuple[list[float], dict[str, Any]]:
        t_lo = self._night_start(T) - 6 * 3600

        def since(ts: list[float]) -> float:
            ts = [t for t in ts if t_lo <= t <= T]
            return min(CAP_MIN, (T - max(ts)) / 60) if ts else CAP_MIN

        ph = [t for pts in self.phone.values() for t, inc in self._increments(pts) if inc <= PHONE_INC_MAX]
        big, small = [], []
        for m, pts in self.counters.items():
            for t, inc in self._increments(list(pts.items())):
                small.append(t)
                if (m == "steps" and inc >= STEP_MIN) or (m == "active_calories" and inc >= KCAL_MIN) or \
                        m in ("stand_time", "flights_climbed", "exercise_time"):
                    big.append(t)
        hr_now_pts = [v for t, v, a in sorted(x for x in self.hr if x[2] <= T and T - 3600 <= x[0] <= T)]
        hr_now = _median(hr_now_pts[-3:]) if hr_now_pts else float("nan")
        Tp = T - 3600
        hr_prev = [v for t, v, a in self.hr if a <= Tp and T - 3 * 3600 <= t <= Tp]
        hr_trend = (hr_now - _median(hr_prev)) if hr_now_pts and hr_prev else 0.0
        t0 = self._night_start(T)
        prior_rhr = [v for a, v in self.rhr if a < t0]
        rhr = prior_rhr[-1] if prior_rhr else (self.rhr[-1][1] if self.rhr else 60.0)
        syncs_1h = sum(1 for s in self.syncs if T - 3600 <= s <= T)
        lt = self._local(T)
        ang = 2 * math.pi * (lt.hour + lt.minute / 60) / 24
        has_hr = 0.0 if math.isnan(hr_now) else 1.0
        hrd = 0.0 if math.isnan(hr_now) else hr_now - rhr
        s_ph, s_mv, s_sm = since(ph), since(big), since(small)
        on_m, off_m = self.usual(T)
        m = (T - t0) / 60
        mid = (on_m + off_m) / 2
        clock = [max(-6.0, min(10.0, (m - on_m) / 60)), max(-6.0, min(10.0, (off_m - m) / 60)),
                 math.cos(2 * math.pi * (m - mid) / 1440), 1.0 if on_m <= m <= off_m else 0.0]
        if with_phone:
            x = [math.log1p(s_ph), math.log1p(s_mv), math.log1p(s_sm), float(s_ph <= 20), float(s_mv <= 15),
                 min(s_ph, s_mv) / 60]
        else:
            x = [math.log1p(s_mv), math.log1p(s_sm), float(s_mv <= 15), s_mv / 60]
        x += [hrd, has_hr, hr_trend, float(syncs_1h), math.cos(ang), math.sin(ang)] + clock + [1.0]
        info = {
            "minutes_since_phone_use": round(s_ph) if with_phone and s_ph < CAP_MIN else None,
            "minutes_since_movement": round(s_mv) if s_mv < CAP_MIN else None,
            "heart_rate": None if math.isnan(hr_now) else round(hr_now, 1),
            "resting_heart_rate": rhr,
            "syncs_last_hour": syncs_1h,
            "usual_bedtime": self._clock_str(t0 + on_m * 60),
            "usual_wake_time": self._clock_str(t0 + off_m * 60),
            "quiet_minutes": min(s_ph if with_phone else CAP_MIN, s_mv),
        }
        return x, info

    def _clock_str(self, t: float) -> str:
        return self._local(t).strftime("%H:%M")

    # -------------------------------------------------------------- predict
    def probability(self, x: list[float], model: str) -> float:
        w = self.weights[model]
        z = 0.0
        for xi, mu, sd, wi in zip(x[:-1], w["mean"], w["sd"], w["w"][:-1]):
            z += (xi - mu) / sd * wi
        z += w["w"][-1]
        return 1.0 / (1.0 + math.exp(-z))

    def evaluate(self, now: float, bed_empty: bool = False) -> dict[str, Any]:
        """Recompute when new data arrives. Returns the new confidence/state.

        ``bed_empty`` comes from an optional bed sensor: an empty bed forces the
        confidence to 0 (and so the state to awake). It is a rule on top of the
        model, not a model input, because there was no bed data to fit against.
        """
        self._prune(now)
        model = "phone" if self.has_phone(now) else "no_phone"
        x, info = self.features(now, model == "phone")
        p = 0.0 if bed_empty else self.probability(x, model)
        prev = self.state
        if self.state == "awake" and p >= ON_THRESHOLD:
            self.state = "asleep"
            self.since = now
            back = min(info["quiet_minutes"], ONSET_BACKDATE_CAP_M)
            self.onset_estimate = now - back * 60 + ONSET_LATENCY_M * 60
            rec = self.nights.setdefault(self._night_key(now), [None, None])
            if rec[0] is None:
                rec[0] = (now - self._night_start(now)) / 60 - back
        elif self.state == "asleep" and p <= OFF_THRESHOLD:
            self.state = "awake"
            self.since = now
            rec = self.nights.setdefault(self._night_key(now), [None, None])
            rec[1] = (now - self._night_start(now)) / 60
        self.last_eval = {
            "confidence": round(p * 100, 1),
            "state": self.state,
            "changed": self.state != prev,
            "model": model,
            **{k: v for k, v in info.items() if k != "quiet_minutes"},
        }
        return self.last_eval

    # ---------------------------------------------------------- persistence
    def to_dict(self) -> dict[str, Any]:
        return {
            "hr": self.hr, "counters": {m: list(p.items()) for m, p in self.counters.items()},
            "phone": self.phone, "syncs": self.syncs, "rhr": self.rhr, "state": self.state,
            "since": self.since, "onset_estimate": self.onset_estimate, "nights": self.nights,
            "last_eval": self.last_eval,
        }

    @classmethod
    def from_dict(cls, tz: tzinfo, data: dict[str, Any], weights: dict | None = None) -> "SleepEstimator":
        est = cls(tz, weights)
        est.hr = [tuple(x) for x in data.get("hr", [])]
        for m, pts in (data.get("counters") or {}).items():
            if m in est.counters:
                est.counters[m] = {float(t): float(v) for t, v in pts}
        est.phone = {k: [tuple(p) for p in v] for k, v in (data.get("phone") or {}).items()}
        est.syncs = list(data.get("syncs", []))
        est.rhr = [tuple(x) for x in data.get("rhr", [])]
        est.state = data.get("state", "awake")
        est.since = data.get("since")
        est.onset_estimate = data.get("onset_estimate")
        est.nights = {k: list(v) for k, v in (data.get("nights") or {}).items()}
        est.last_eval = data.get("last_eval") or {}
        return est
