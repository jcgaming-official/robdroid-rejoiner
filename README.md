# 🤖 Robdroid Rejoiner

[![Python Version](https://img.shields.io/badge/Python-3.7+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Android-green.svg?style=for-the-badge&logo=android&logoColor=white)](https://developer.android.com)
[![Environment](https://img.shields.io/badge/Environment-Termux-orange.svg?style=for-the-badge)](https://termux.dev)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg?style=for-the-badge)](#)

An automated Roblox rejoiner, optimizer, and health-monitor for Android devices. This Python script runs in **Termux** (or via a connected PC) and leverages Android Debug Bridge (ADB) to automatically relaunch Roblox if it crashes, perform periodic RAM optimization, and send real-time status updates directly to your Discord server via Webhooks. It makes your device unstoppable for 24/7 AFK farming, which is especially helpful for devices prone to frequent Roblox crashes.

---

## 📌 Table of Contents
- [✨ Features](#-features)
- [📋 Prerequisites](#-prerequisites)
- [⚙️ Configuration](#️-configuration)
- [🚀 Installation \& Setup](#-installation--setup)
  - [1. Termux Initial Setup \& Download](#1-termux-initial-setup--download)
  - [2. Setting up ADB (Android Debug Bridge)](#2-setting-up-adb-android-debug-bridge)
    - [Option A: Rooted Devices (Easiest)](#option-a-rooted-devices-easiest)
    - [Option B: Non-Rooted Devices (Android 11+)](#option-b-non-rooted-devices-android-11)
    - [Option C: Non-Rooted Devices (Android 10 \& Older)](#option-c-non-rooted-devices-android-10--older)
- [▶️ Running the Script](#️-running-the-script)
  - [Running in the Background](#running-in-the-background)
- [👾 Discord Embed Visuals](#-discord-embed-visuals)
- [🛡️ Is this Safe?](#️-is-this-safe)
- [⚠️ Disclaimer](#️-disclaimer)

---

## ✨ Features

* **🔄 Auto Rejoiner (Crash Detection)**: Continuously checks if the Roblox app is active and in focus. Relaunches the game instantly via a deep link if it crashes or closes.
* **🧹 Standalone Device Optimization**: Periodically force-closes all other third-party background applications (excluding Termux and Roblox itself) to free up system memory (RAM).
* **🔄 Scheduled Passive Rejoin**: Periodically force-restarts Roblox (e.g. hourly) to combat Roblox's memory leaks and prevent thermal throttling.
* **📊 Live Device Analytics**: Fetches real-time RAM usage (Total, Used, Free in GB) and battery health directly from your system.
* **💬 Rich Discord Webhook Logs**: Sends color-coded embedded notifications for:
  * 🟢 **Script Started**: Device info, battery, and current RAM usage.
  * 🔴 **Crash Detected**: Running duration prior to crash, battery, and RAM status.
  * 🟠 **Passive Rejoin**: Scheduled restart metrics.
  * 🔵 **RAM Optimization**: Count of terminated background apps and RAM status.
  * ⚪ **Script Stopped**: Total runtime duration upon script termination (Ctrl+C).

---

## 📋 Prerequisites

To run this script, your Android device requires:
1. **Termux**: The terminal emulator app for Android. [Download it from F-Droid](https://f-droid.org/en/packages/com.termux/) (do **not** use the outdated Google Play Store version).
2. **Termux:API** (Optional, but recommended for better integration).
3. **Developer Options** enabled on your device:
   * Go to *Settings -> About Phone*.
   * Tap *Build Number* 7 times to unlock Developer Options.
   * Go to *Developer Options* and enable **USB Debugging** (and **Wireless Debugging** for non-rooted devices).

---

## ⚙️ Configuration

Open [robdroid_rejoiner.py](file:///c:/Users/quiet/robdroid/robdroid_rejoiner.py) in a text editor to configure the settings under the `# --- Configuration ---` section:

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `CHECK_INTERVAL_SECONDS` | `120` | Interval in seconds to poll and check if Roblox is active. |
| `DEEP_LINK` | `"roblox://experiences/start?placeId=..."` | The Roblox game deep link containing the Target Place ID to join. |
| `DISCORD_WEBHOOK_URL` | `"Your_Discord_Webhook_URL"` | Your Discord channel webhook URL for logs. (Leave empty to disable logging). |
| `PASSIVE_REJOIN_ENABLED` | `True` | Set to `True` to enable scheduled Roblox force-restarts. |
| `PASSIVE_REJOIN_INTERVAL_MINUTES` | `60` | How often in minutes to force-restart Roblox. |
| `DEVICE_OPTIMIZATION_ENABLED` | `True` | Set to `True` to clean RAM and close background apps. |
| `DEVICE_OPTIMIZATION_INTERVAL_MINUTES` | `30` | How often in minutes to optimize the device. |

> [!TIP]
> **How to get a Place ID**: 
> Go to the Roblox game page in a browser. The Place ID is the long number in the URL (e.g., `https://www.roblox.com/games/97598239454123/Game-Name` has Place ID `97598239454123`). Update the `DEEP_LINK` variable with your Place ID.

---

## 🚀 Installation & Setup

### 1. Termux Initial Setup & Download
Open **Termux** on your Android device and run the following commands to update packages, install dependencies, and download the script:

```bash
# Update package repositories
pkg update && pkg upgrade -y

# Install Python, Git, and Android Tools (contains ADB)
pkg install python git android-tools -y

# Allow Termux to access external storage
termux-setup-storage

# Clone this repository
git clone https://github.com/jcgaming-official/robdroid-rejoiner.git

# Copy the folder to your device's shared Download folder (makes configuring via Android text editors easy)
cp -r robdroid-rejoiner /storage/emulated/0/Download/

# Navigate to the copied folder
cd /storage/emulated/0/Download/robdroid-rejoiner
```

---

### 2. Setting up ADB (Android Debug Bridge)

The script uses ADB to communicate with the Android OS to check the screen state and launch apps. ADB must be authorized and running locally.

#### Option A: Rooted Devices (Easiest)
If your device is rooted, you can easily configure ADB loopback:
1. Open Termux and switch to root:
   ```bash
   su
   ```
2. Start the ADB daemon:
   ```bash
   adb start-server
   ```
3. Grant Superuser permission to ADB if prompted.

#### Option B: Non-Rooted Devices (Android 11+)
This method uses **Wireless Debugging** to pair Termux to the device itself.
1. Connect to a Wi-Fi network.
2. Go to **Developer Options** -> Enable **Wireless Debugging**.
3. Tap on **Wireless Debugging** -> select **Pair device with pairing code**. Note the **IP address**, **Port**, and **Pairing Code**.
4. Open Termux (you can use Split Screen mode to view both Developer Options and Termux).
5. In Termux, pair ADB using the port and code from step 3:
   ```bash
   adb pair 127.0.0.1:YOUR_PAIRING_PORT
   ```
   *(Enter the 6-digit pairing code when prompted)*
6. Now go back to the Wireless Debugging main screen in Developer Options and check the port under **IP address & Port** (Note: the pairing port and connection port are usually different!).
7. Connect to ADB in Termux:
   ```bash
   adb connect 127.0.0.1:YOUR_CONNECTION_PORT
   ```
8. Verify connection:
   ```bash
   adb devices
   ```
   *(It should list `127.0.0.1:PORT device`)*

#### Option C: Non-Rooted Devices (Android 10 & Older)
Since local pairing is not natively supported on Android 10 and below, you will need a computer to initialize ADB:
1. Connect your Android device to a computer via USB cable.
2. Ensure **USB Debugging** is enabled on the device.
3. On your computer, open a terminal/command prompt and run:
   ```bash
   adb tcpip 5555
   ```
4. You can now disconnect the USB cable.
5. In Termux on your phone, connect to the local ADB daemon:
   ```bash
   adb connect 127.0.0.1:5555
   ```
6. Verify connection by running `adb devices` in Termux.

> [!IMPORTANT]
> If you reboot your device (non-rooted), you will need to repeat the ADB connection steps (`adb connect`) to re-establish the bridge.

---

## ▶️ Running the Script

1. Navigate to the copied repository folder in your device's shared Download folder:
   ```bash
   cd /storage/emulated/0/Download/robdroid-rejoiner
   ```
2. Configure your parameters (like `DISCORD_WEBHOOK_URL` and `DEEP_LINK`) inside the script.
3. Keep the Termux session alive:
   To prevent Android from putting Termux to sleep, tap **Acquire wake lock** in the Termux notification bar, or run:
   ```bash
   termux-wake-lock
   ```
4. Run the Python script:
   ```bash
   python robdroid_rejoiner.py
   ```

### Running in the Background
To run the script in the background so you can close Termux:
```bash
nohup python robdroid_rejoiner.py > output.log 2>&1 &
```
To monitor the logs in real-time:
```bash
tail -f output.log
```
To stop the background process:
```bash
pkill -f robdroid_rejoiner.py
```

---

## 👾 Discord Embed Visuals

Here is an example of what the real-time notifications look like on Discord:

### 🟢 Roblox Script Started
> **Initial boot sequence completed.**
>
> * **Status / ID:** Started
> * **Session Duration:** 0secs
> * **RAM Usage:** 3.4gb out of 8gb (4.6gb left)
> * **Time Logged:** 04:32pm
> * **Device Battery:** 87%
>
> *Robdroid Rejoiner | Wed Jun 24 16:32:10 2026*

---

### 🔴 Roblox Crash #1 Detected
> **Game lost focus or forcefully closed.**
>
> * **Status / ID:** Crash #1
> * **Session Duration:** 2hrs 15mins 42secs
> * **RAM Usage:** 5.1gb out of 8gb (2.9gb left)
> * **Time Logged:** 06:47pm
> * **Device Battery:** 62%
>
> *Robdroid Rejoiner | Wed Jun 24 18:47:52 2026*

---

## 🛡️ Is this Safe?

Yes, this script is **100% safe** to use. Here is why:
* **No Authentication / Credentials**: The script never requests, accesses, or handles your Roblox username, password, security cookies, or session details.
* **No Client Modification**: It does not inject code, hook process memory, or modify the Roblox application files, meaning there is no risk of anti-cheat bans.
* **Native Android Commands**: It communicates entirely through official Android Debug Bridge (ADB) developer commands (`am start`, `am force-stop`, and checking the currently focused window name via window dumps).
* **Privacy Focused**: The only network requests made by this script are outgoing calls to your own custom Discord Webhook URL for status reports.

---

## ⚠️ Disclaimer

This tool is not affiliated with, authorized, or endorsed by Roblox Corporation. It is designed to assist in monitoring applications and restarting them under normal debugging protocols via ADB. Use it responsibly and at your own risk.
