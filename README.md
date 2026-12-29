# Health Bridge: the Home Assistant integration for Health Assistant Link

<p align="center">
  <img src="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/8c/0a/b3/8c0ab330-3e85-27b2-8532-e1f912c29fb6/AppIcon-0-0-1x_U007ephone-0-1-85-220.png/460x0w.webp" alt="Health Assistant Link Icon" width="120"/>
  <img src="https://is1-ssl.mzstatic.com/image/thumb/PurpleSource221/v4/77/b8/20/77b82043-ced8-8c60-fc24-a92c09aa53a6/Placeholder.mill/1024x1024bb.png" alt="Phone Assistant Link Icon" width="120"/>
</p>

<p align="center">
  🌐 <a href="https://healthassistantlink.com"><b>healthassistantlink.com</b></a>
  &nbsp;•&nbsp;
  📱 <a href="https://apps.apple.com/us/app/health-assistant-link/id6745420767">App Store</a>
  &nbsp;•&nbsp;
  📚 <a href="https://healthassistantlink.com/stories">User Stories</a>
</p>

> [!TIP]
> ### 🆕 Meet **Phone Assistant Link** — Screen Time and App Blocking, now in Home Assistant
> A brand-new companion app that brings **Apple Screen Time** into your smart home. Block apps and app groups, set daily usage limits, and apply temporary allow/block overrides — all from Home Assistant, with usage and more surfaced as sensors.
>
> ✨ Uses the **same Health Bridge integration** — just pick **Phone Assistant Link** during setup.
> 📱 _App Store — [Download Now](https://apps.apple.com/nz/app/phone-assistant-link/id6806541422)._

**Health Bridge** is a custom integration for [Home Assistant](https://www.home-assistant.io/) that connects with the companion iOS apps **[Health Assistant Link](https://apps.apple.com/us/app/health-assistant-link/id6745420767)** (Apple Health → Home Assistant) and the new **Phone Assistant Link** (Apple Screen Time → Home Assistant) to bring your iPhone data into your smart home.

> 🆓 **Free to use.** Health Assistant Link is free to download and use to sync your Apple Health data into Home Assistant. An optional paid upgrade unlocks **automated syncing**, so your data keeps updating in the background without manual taps.

---

## 💡 Recommendations

For the most reliable syncing:

- Keep the **Health Assistant Link** iPhone app open in the background.
- Install the **Apple Watch app** and add the moon-icon **Health Assistant complication** to the watch face you wear, including overnight. This lets your watch sync much more often and fills overnight gaps in heart rate and other readings.
- Use **Shortcuts** to schedule automatic syncs at **8:00 AM**, **4:00 PM**, and **12:00 AM**.
- Aim to open the app at least once per day (this can be easily done as part of a "sleep mode" shortcut).
- Add one of the Lock Screen widgets.

This setup creates optimal conditions for consistent, regular syncing of your Apple Health data to Home Assistant. For the full checklist, see [Best results](https://healthassistantlink.com/best-results).

> 💡 Want ideas? See how others use their data in our [User Stories](https://healthassistantlink.com/stories).

---

## 🚀 Installation


### 1. Install Health Assistant Link (iOS App)
You’ll need the companion iOS app installed on your iPhone:  
👉 [Download Health Assistant Link on the App Store](https://apps.apple.com/us/app/health-assistant-link/id6745420767)

The app is **free to use**. Automated syncing is available as an optional paid upgrade.

### 2. Install Health Bridge from the Marketplace
Open **Health Bridge** in the Home Assistant Marketplace:

[![Open Health Bridge in the Marketplace of your Home Assistant instance.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?category=integration&repository=health_bridge&owner=gregt1993)

If you're asked to add it as a custom repository, select **Add**. You may need to connect your GitHub account first, then open the link again.

> Using Home Assistant 2026.10 or older? The same link opens Health Bridge in [HACS](https://hacs.xyz/), which needs to be installed first.

---

## ⚙️ Setup

### Home Assistant Setup
1. Open **Health Bridge** in the Marketplace using the [link above](https://my.home-assistant.io/redirect/marketplace_repository/?category=integration&repository=health_bridge&owner=gregt1993).

2. Select **Install**, then confirm (**Download** in HACS). Once it's done, the page shows Health Bridge as installed.  
   <img width="600" alt="Health Bridge installed in the Home Assistant Marketplace" src="https://raw.githubusercontent.com/gregt1993/Health_Bridge/main/images/marketplace.png" />

3. Restart Home Assistant if it asks you to.

4. In the **Integrations** menu, click **Add Entry**, select if you're setting up Health Assistant Link or Phone Assistant Link, enter a secret token, and submit.  
   <img width="600" alt="image" src="https://github.com/user-attachments/assets/582cf776-f3d2-479c-9e28-c76317be4c65" />

---

### iOS App Setup
1. Open the **Health Assistant Link** app.  
   👉 [Download here](https://apps.apple.com/us/app/health-assistant-link/id6745420767) if not already installed.  
<img width="250" alt="Screenshot iPhone 17 Pro 02-09-2026 at 9 24 29 PM" src="https://github.com/user-attachments/assets/29aeddc6-b7a9-498a-8199-30998689d1e6" />


2. Accept all required permissions.  
   <img width="250" alt="Screenshot iPhone 17 Pro 02-09-2026 at 9 24 34 PM" src="https://github.com/user-attachments/assets/08d9d91b-ce51-4fa8-a650-953bccf4b163" />
   <img width="250" alt="IMG_5529" src="https://github.com/user-attachments/assets/14880e0a-cb44-4850-8f76-bfa2f7e68a28" />

3. Enter your **Home Assistant external URL**, your name, and the secret token you created earlier.   
   <img width="250" alt="Screenshot iPhone 17 Pro 02-09-2026 at 9 25 03 PM" src="https://github.com/user-attachments/assets/99495bfb-1ec9-4c30-a44b-eb5a9644d409" />


4. Test the connection to confirm the URL is correct.
   
   <img width="250" alt="Screenshot iPhone 17 Pro 02-09-2026 at 9 25 08 PM" src="https://github.com/user-attachments/assets/e3aa1b17-c40b-4b96-99a4-0f8a544fd060" />

5. **(Optional) Upgrade for automated syncing.** The app is free to use with manual syncing. If you’d like your data to sync automatically in the background, subscribe to the optional automated syncing upgrade.  
   <img width="250" alt="Screenshot iPhone 17 Pro 02-09-2026 at 9 25 18 PM" src="https://github.com/user-attachments/assets/0e961ba1-320b-498d-950e-a49057268870" />
   
6. Tap **Sync Now** to start syncing. Leaving the app open in the background improves reliability.    
   
   <img width="250" alt="Screenshot iPhone 17 Pro 02-09-2026 at 9 27 27 PM" src="https://github.com/user-attachments/assets/b1d6c500-9de5-4a70-a5a8-541c9ea94c03" />



---

## 📱 Phone Assistant Link (Screen Time)

**Phone Assistant Link** is a separate companion app that uses the **same Health Bridge integration** to bring **Apple Screen Time** controls into Home Assistant. Instead of health data, it exposes app-restriction and usage entities you can automate.

**What you can do from Home Assistant:**
- 🔒 **Block apps & app groups** — flip a switch to shield selected apps.
- ⏳ **Daily usage limits** — set a per-group allowance; the app auto-blocks when it's reached.
- ⏱️ **Temporary overrides** — apply a timed allow/block that expires on its own.
- 📊 **Usage sensors** — approximate, privacy-preserving screen-time minutes per app/group.
- 🚫 **Blocked-opens sensors** — an approximate daily count of how often a blocked app was opened (resets daily).

**Setup:** identical to the steps above — install Health Bridge from the Marketplace, add an entry and choose **Phone Assistant Link** in step 4, then enter your Home Assistant URL and secret token in the app.

> ℹ️ **Privacy note:** Screen Time metrics are approximate by design. Apple's on-device APIs keep app identities private and don't expose exact open counts, so usage minutes and blocked-opens are best read as trends rather than precise figures.

---

## 😴 Sleep Estimate (Beta)

> ⚠️ **Beta:** this feature is experimental. It was tuned on a small amount of data, so accuracy will vary from person to person, and it may change in future updates. Don't rely on it for anything safety-critical.

Apple Health only shares sleep data the next morning. The Sleep Estimate works out whether you're asleep **right now**, updating each time your phone syncs, so you can use it in overnight automations.

**Entities:**
- **Sleep confidence** (%): how confident it is that you're asleep.
- **Asleep** (on/off): flips to asleep above 50% and back to awake below 40%. Attributes include the estimated time you fell asleep.
- **Accuracy vs Apple Health** (%): how closely last night's estimate matched Apple's sleep record, minute by minute, from 2 hours before you fell asleep to 2 hours after you woke. Attributes show both sets of times, how many minutes late each call was, and a 7-night average. Past nights are scored from Home Assistant's history when it first starts.

**What it uses:** heart rate, movement and resting heart rate from **Health Assistant Link** (required), phone use from **Phone Assistant Link** (optional, but the strongest sign you're still awake), and your usual bedtime, which it learns over the first few nights. It does not use your Apple sleep data. You can also add a bed occupancy sensor: when the bed is empty it always reports awake.

**Learns over time:** each morning, once Apple's sleep record for the night arrives, it checks how its overnight estimates compared and adjusts itself to you (starting after 3 nights). Changes are only kept if they would have done better on recent nights. It only learns from past data, it never changes your recorded history. The `learned_nights` attribute shows how many nights it has learned from, and the **Reset sleep learning** button puts it back to the starting settings. Learning needs an Apple Watch worn overnight.

**Setup:** add an entry, choose **Sleep estimate (Beta)**, pick the Health Assistant Link user and Phone Assistant Link device, and optionally a bed sensor.

---

## 🆘 Support

- 🌐 [Website: healthassistantlink.com](https://healthassistantlink.com)  
- 📱 [Health Assistant Link App](https://apps.apple.com/us/app/health-assistant-link/id6745420767)  
- 🛠 [Health Bridge in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?category=integration&repository=health_bridge&owner=gregt1993)  
- 📚 [User Stories & guides](https://healthassistantlink.com/stories)  
- 💬 Join the Home Assistant community for troubleshooting and discussion.

---

## Community Projects

- 📊 Check out this Dashboard card by BrainDeLook: https://github.com/BrainDeLook/health-bridge-dashboard-card

---

## 📄 License
This project is licensed under the MIT License.
