# Test WatchProject on TicWatch 5 Pro

Use this guide to run the **WatchProject** Wear OS app (Kotlin) on your **TicWatch 5 Pro** and view sensor readings on your computer via Logcat.

---

## Prerequisites

- **Android Studio** (latest stable) installed
- **WatchProject** opened: **File → Open** → `D:\WatchProject`
- **TicWatch 5 Pro** charged and powered on
- **Same Wi‑Fi network** for watch and PC (for Wi‑Fi debugging), or USB connection if your setup supports it

---

## Step 1: Enable Developer options on the watch

1. On the TicWatch 5 Pro: open **Settings** (swipe down or open from app list).
2. Go to **System → About**.
3. Find **Build number** and **tap it 7 times**.
4. You should see: “You are now a developer!”
5. Go back: **System** → you should now see **Developer options**.

---

## Step 2: Enable ADB debugging on the watch

1. On the watch: **Settings → System → Developer options**.
2. Turn **ADB debugging** **ON**.
3. If you see **Debug over Bluetooth** or **Wireless debugging**, you can use that for Wi‑Fi (see Step 3b).

---

## Step 3: Connect the watch to your computer

You can use **Wi‑Fi debugging** (recommended) or **Bluetooth** (if Android Studio supports it for your setup). TicWatch 5 Pro typically does **not** connect via USB to the PC like a phone.

### Option A: Wi‑Fi debugging (recommended)

1. On the watch: **Developer options → Wireless debugging** (or **ADB over network**). Turn it **ON**.
2. Note the **IP address and port** shown (e.g. `192.168.1.10:5555`).
3. On your PC, open a terminal (PowerShell or Command Prompt).
4. Go to the folder where `adb` is (e.g. inside Android Studio’s SDK:  
   `%LOCALAPPDATA%\Android\Sdk\platform-tools`, or use **Tools → Device Manager** and then terminal from Android Studio).
5. Run (replace with the IP and port from the watch):
   ```bash
   adb connect 192.168.1.10:5555
   ```
6. If asked on the watch to **Allow USB debugging**, tap **Allow** (and optionally “Always allow from this computer”).
7. Check that the device is connected:
   ```bash
   adb devices
   ```
   You should see your watch’s IP:port with status `device`.

### Option B: Pair then connect (if the watch shows “Pair device with pairing code”)

1. On the watch: **Developer options → Wireless debugging** → **Pair device with pairing code**. Note **IP, port, and pairing code**.
2. On PC:
   ```bash
   adb pair <IP>:<pair_port>
   ```
   Enter the pairing code when asked. Then:
   ```bash
   adb connect <IP>:<connect_port>
   ```
3. Verify with:
   ```bash
   adb devices
   ```

---

## Step 4: Run the app on the TicWatch 5 Pro

1. In Android Studio, in the **device dropdown** (toolbar), select your **TicWatch 5 Pro** (it may appear as model name or IP:port).
2. Set run configuration to **app-wear**.
3. Click **Run (▶)**.
4. The app installs and launches on the watch. On first run, if the app asks for **Body sensors** (heart rate), tap **Allow**.
5. You should see **Watch sensors**, live **Accel**, **Gyro**, and **HR** on the watch screen.

---

## Step 5: View sensor readings on your computer (Logcat)

1. In Android Studio: **View → Tool Windows → Logcat**.
2. In Logcat, select your **TicWatch 5 Pro** in the device dropdown.
3. In the filter box, type: **`WatchSensors`**
4. You’ll see lines like:
   - `READINGS accel=[…] gyro=[…] hr=…`

Readings are printed every ~500 ms. On the real watch you get **real accelerometer, gyroscope, and heart rate** data.

---

## Summary

| Step | Action |
|------|--------|
| 1 | Enable **Developer options** (tap Build number 7× in Settings → System → About) |
| 2 | Turn **ADB debugging** ON in Developer options |
| 3 | Connect via **Wi‑Fi**: enable Wireless debugging on watch, then `adb connect <IP>:<port>` on PC |
| 4 | In Android Studio, select **TicWatch 5 Pro**, run **app-wear** |
| 5 | In **Logcat**, select watch, filter **WatchSensors** to see readings on PC |

---

## Compatible with

- **Project:** WatchProject (Kotlin, Wear OS)
- **Module:** `app-wear`
- **Watch:** TicWatch 5 Pro (Wear OS)

---

## Troubleshooting

- **Watch not in device list:** Run `adb devices`; if “unauthorized”, check the watch for “Allow USB debugging” and tap Allow. Re-run `adb connect` if needed.
- **Connection drops:** Keep watch and PC on the same Wi‑Fi; reconnect with `adb connect <IP>:<port>`.
- **No heart rate in Logcat:** Grant **Body sensors** permission when the app asks on the watch.
