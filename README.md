# WatchProject (Wear OS)

Kotlin **Wear OS** app for the **TicWatch 5 Pro**: reads sensors (accelerometer, gyroscope, heart rate) and streams readings to your computer via Logcat. Ready for seizure-detection logic later.

---

## Is it ready to test on the watch?

**Yes.** You can test:

- On a **Wear OS emulator** (see [Test on emulator](docs/TEST-ON-EMULATOR.md)).
- On your **TicWatch 5 Pro** (see [Test on TicWatch 5 Pro](docs/TEST-ON-TICWATCH.md)).

Both guides are compatible with this project (Kotlin, `app-wear`, TicWatch 5 Pro).

---

## Quick start

1. Open **Android Studio** → **Open** → select this folder (`D:\WatchProject`).
2. Wait for **Gradle sync** to finish.
3. Choose how to run:
   - **Emulator:** follow [docs/TEST-ON-EMULATOR.md](docs/TEST-ON-EMULATOR.md) to create a Wear OS device, start it, and run `app-wear`.
   - **TicWatch 5 Pro:** follow [docs/TEST-ON-TICWATCH.md](docs/TEST-ON-TICWATCH.md) to enable ADB, connect over Wi‑Fi, and run `app-wear`.

---

## View sensor readings on your computer

- Run `app-wear` on the emulator or TicWatch.
- In Android Studio: **Logcat** → select the device → filter by **`WatchSensors`**.
- You’ll see lines like: `READINGS accel=[…] gyro=[…] hr=…`.

---

## Docs (all steps in .md files)

| Doc | What it covers |
|-----|----------------|
| [docs/TEST-ON-EMULATOR.md](docs/TEST-ON-EMULATOR.md) | Create Wear OS emulator, run app, view Logcat on PC |
| [docs/TEST-ON-TICWATCH.md](docs/TEST-ON-TICWATCH.md) | Enable dev options on TicWatch 5 Pro, connect via Wi‑Fi ADB, run app, view Logcat on PC |

All steps in these files are compatible with:

- **Project:** WatchProject (this repo)
- **App:** `app-wear` (Kotlin, Wear OS)
- **Watch:** TicWatch 5 Pro (for the physical device guide)

---

## Next steps (detection)

Sensor collection and seizure-detection logic can go in:

- `app-wear/src/main/java/com/watchproject/wear/monitor/AttackDetectorService.kt`
