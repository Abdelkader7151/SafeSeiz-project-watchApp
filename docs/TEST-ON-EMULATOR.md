# Test WatchProject on Wear OS Emulator

Use this guide to run the **WatchProject** Wear OS app (Kotlin) on an **Android Studio Wear OS emulator** and view sensor readings on your computer.

---

## Prerequisites

- **Android Studio** (latest stable) installed
- **WatchProject** opened in Android Studio: **File → Open** → select `D:\WatchProject`
- Gradle sync finished (no errors)

---

## Step 1: Create a Wear OS virtual device

1. In Android Studio: **Tools → Device Manager** (or the device dropdown → **Device Manager**).
2. Click **Create device** (or **+**).
3. In **Category**, select **Wear OS**.
4. Pick a hardware profile (e.g. **Wear OS Large Round** or **Wear OS Small Round**) → **Next**.
5. Select a **system image** for a recent API level (e.g. **API 35** or newer).
   - If needed, click **Download** next to the image and wait for it to finish.
6. Click **Next** → **Finish**.

---

## Step 2: Start the emulator

1. In **Device Manager**, find your Wear OS virtual device.
2. Click the **Play (▶)** button to start the emulator.
3. Wait until the watch home screen appears.

---

## Step 3: Run the app on the emulator

1. In the toolbar, set the **run configuration** to **app-wear**.
2. In the **device dropdown**, select your **Wear OS emulator** (e.g. "Wear OS Large Round API 35").
3. Click **Run (▶)**.
4. The app installs and launches on the emulator. You should see **Watch sensors**, status, sensor counts, and **Accel / Gyro / HR** values (emulator may show "-" for some sensors).

---

## Step 4: View sensor readings on your computer (Logcat)

1. In Android Studio: **View → Tool Windows → Logcat** (or the **Logcat** tab at the bottom).
2. In Logcat, select your **Wear OS emulator** in the device dropdown.
3. In the **filter/search** box, type: **`WatchSensors`**
4. You’ll see lines like:
   - `READINGS accel=[…] gyro=[…] hr=…`

Sensor data is printed every ~500 ms. On emulator, **heart rate** and some motion sensors may be simulated or show "-".

---

## Summary

| Step | Action |
|------|--------|
| 1 | Create Wear OS virtual device (Device Manager → Create device → Wear OS) |
| 2 | Start the emulator (Play in Device Manager) |
| 3 | Run **app-wear** on the emulator (Run ▶ with device = emulator) |
| 4 | Open **Logcat**, select emulator, filter by **WatchSensors** to see readings on PC |

---

## Compatible with

- **Project:** WatchProject (Kotlin, Wear OS)
- **Module:** `app-wear`
- **Watch model:** Any Wear OS emulator (same app runs on **TicWatch 5 Pro**; see **TEST-ON-TICWATCH.md**).
