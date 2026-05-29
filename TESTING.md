# AttackDetectorService Testing Guide

## Overview

This document explains how to test the **Hybrid Strategy** implementation in AttackDetectorService:
- **Normal Mode**: Groups 5 seconds of data and calculates an average → **12 readings/minute**
- **Event Mode**: HR change ≥5 bpm or SpO₂ change ≥3% → **immediate 1-second high-resolution reading**

---

## Test Structure

### 1. Unit Tests (`src/test/java/`)
**File**: `AttackDetectorServiceTest.kt`

Tests the core logic without Android framework dependencies using Mockito:

| Test | Purpose |
|------|---------|
| `testNormalMode_BuffersAnd_Averages5Seconds` | Verify 5-second buffering and averaging |
| `testEventMode_HR_DeltaGreaterOrEqual5_Triggers` | Verify HR ≥5 bpm triggers event |
| `testEventMode_SpO2_DeltaGreaterOrEqual3_Triggers` | Verify SpO₂ ≥3% triggers event |
| `testEventMode_BelowThreshold_ContinuesNormalMode` | Verify no false triggers below thresholds |
| `testNormalMode_ProducesExactly12ReadingsPerMinute` | Verify reading rate is 12/min |
| `testStatePersistence_BaselinesUpdateAfterNormalSend` | Verify baseline tracking |
| `testTimestamp_Increments5SecondsExactly` | Verify timestamp precision |
| `testEventMode_FlushesPendingNormalBuffer` | Verify buffer flush on event |
| `testZeroValueHandling_PreventsFalsePositives` | Verify safe handling of startup 0 values |

### 2. Integration Tests (`src/androidTest/java/`)
**File**: `AttackDetectorServiceIntegrationTest.kt`

Tests with Android framework on device/emulator:

| Test | Purpose |
|------|---------|
| `normalModeIntegration_BuffersAndAverages` | Simulate real sensor readings |
| `eventModeIntegration_HighResolutionResponse` | Simulate critical event response |
| `readingRateIntegration_12PerMinute` | Verify production rate |
| `thresholdIntegration_EdgeCases` | Test boundary conditions |
| `hybridStrategyIntegration_StateTransitions` | Test mode transitions |

---

## Running the Tests

### Prerequisites
- Android Studio 2024.1 or later
- Android SDK 30+ (for wear-os)
- Gradle 8.6+

### Unit Tests (Local JVM Tests)

**From Android Studio:**
1. Right-click `AttackDetectorServiceTest.kt` in the project tree
2. Select **Run 'AttackDetectorServiceTest'**
3. Or click the ▶ icon next to the class name

**From Terminal:**
```bash
cd "d:\SafeSeiz project\SafeSeiz_Project"
./gradlew.bat test --tests "com.watchproject.wear.monitor.AttackDetectorServiceTest"
```

**Expected Output:**
```
✓ Normal Mode Averaging Test PASSED
✓ Event Mode HR Threshold Test PASSED (delta=5 bpm)
✓ Event Mode SpO2 Threshold Test PASSED (delta=3%)
✓ Below Threshold Test PASSED (continues normal mode)
✓ Reading Rate Test PASSED (12 readings/min)
✓ State Persistence Test PASSED
✓ Timestamp Precision Test PASSED
✓ Buffer Flush on Event Test PASSED
✓ Zero Value Handling Test PASSED

Tests passed: 9
```

### Integration Tests (Android Device/Emulator)

**From Android Studio:**
1. Connect Android device or start emulator
2. Right-click `AttackDetectorServiceIntegrationTest.kt` in the project tree
3. Select **Run 'AttackDetectorServiceIntegrationTest'**

**From Terminal:**
```bash
cd "d:\SafeSeiz project\SafeSeiz_Project"
./gradlew.bat connectedAndroidTest --tests "com.watchproject.wear.monitor.AttackDetectorServiceIntegrationTest"
```

**Expected Output:**
```
✓ Integration Test: Normal Mode PASSED (avg HR=71, SpO2=96%)
✓ Integration Test: Event Mode PASSED (HR Δ=7 bpm, SpO2 Δ=4%)
✓ Integration Test: Reading Rate PASSED (12 readings/minute)
✓ Integration Test: Threshold Edge Cases PASSED
✓ Integration Test: State Transitions PASSED (Normal → Event → Normal)

Tests passed: 5
```

### Run All Tests at Once

```bash
cd "d:\SafeSeiz project\SafeSeiz_Project"
./gradlew.bat test connectedAndroidTest
```

---

## Test Scenarios

### Scenario 1: Normal Mode (Steady State)
```
Time(s) | HR  | SpO2 | Mode   | Action
--------|-----|------|--------|------------------------------------------
1       | 70  | 96   | Normal | Buffer
2       | 72  | 97   | Normal | Buffer
3       | 71  | 96   | Normal | Buffer
4       | 70  | 98   | Normal | Buffer
5       | 73  | 97   | Normal | SEND avg(71, 96) → 12 readings/min ✓
6       | 70  | 96   | Normal | Buffer (next window)
...
```

### Scenario 2: Event Mode (HR Spike)
```
Time(s) | HR  | SpO2 | Delta      | Mode    | Action
--------|-----|------|------------|---------|------------------------------------------
5       | 71  | 96   | —          | Normal  | SEND avg(71, 96)
6       | 72  | 97   | —          | Normal  | Buffer
7       | 78  | 95   | HR: +7bpm  | Event   | FLUSH buffer → SEND raw(78, 95) ✓
8       | 76  | 94   | HR: +5bpm  | Event   | SEND raw(76, 94) ✓
9       | 74  | 95   | HR: +3bpm  | Normal  | Resume normal buffering ✓
```

### Scenario 3: Event Mode (SpO₂ Drop)
```
Time(s) | HR  | SpO2 | Delta        | Mode    | Action
--------|-----|------|--------------|---------|------------------------------------------
10      | 72  | 96   | —            | Normal  | Buffer
11      | 71  | 93   | SpO2: -3%    | Event   | FLUSH buffer → SEND raw(71, 93) ✓
12      | 70  | 91   | SpO2: -5%    | Event   | SEND raw(70, 91) ✓
13      | 71  | 92   | SpO2: -4%    | Event   | SEND raw(71, 92) ✓
14      | 72  | 94   | SpO2: -2%    | Normal  | Resume normal buffering ✓
```

---

## Coverage Metrics

### What's Tested

✓ **Core Logic**
- HR and SpO₂ averaging algorithm
- Event detection thresholds (HR≥5, SpO₂≥3)
- Normal mode buffering (5-second windows)
- Event mode high-resolution (1-second readings)

✓ **State Management**
- Baseline tracking and updates
- Buffer flushing on events
- Timestamp precision (microsecond)
- Zero-value handling during startup

✓ **Edge Cases**
- Exact threshold values (HR=5, SpO₂=3)
- Just below threshold (no trigger)
- Partial buffer flush
- State transitions (Normal ↔ Event)

✓ **Data Integrity**
- Reading rate (12 readings/min in normal mode)
- Timestamp increments (exactly 5 seconds)
- Sensor value averaging
- Accel/Gyro averaging

### What's NOT Tested (Manual/Integration)
- Actual Android sensor event delivery
- Wearable data layer transmission
- SharedPreferences persistence
- Phone connectivity detection
- Notification updates
- Service lifecycle (onCreate, onDestroy, onBind)

---

## Debugging Failures

### If tests fail...

**1. Check JUnit version compatibility**
```bash
./gradlew.bat -v
```

**2. Run tests with verbose output**
```bash
./gradlew.bat test -i --stacktrace
```

**3. Rebuild project**
```bash
./gradlew.bat clean build
```

**4. Check Android emulator is running**
```bash
adb devices
```

**5. View detailed test logs**
- In Android Studio: **View** → **Tool Windows** → **Logcat**
- Filter by tag: `DETECTOR_TEST`

---

## Test Report Generation

Generate HTML test reports:

```bash
./gradlew.bat test
# Report location: app-wear/build/reports/tests/test/index.html

./gradlew.bat connectedAndroidTest
# Report location: app-wear/build/reports/androidTests/connected/index.html
```

---

## Continuous Integration

### GitHub Actions Example

Add to `.github/workflows/test.yml`:

```yaml
name: Run Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-java@v3
        with:
          java-version: 17
      - run: ./gradlew.bat test
      - uses: actions/upload-artifact@v3
        if: failure()
        with:
          name: test-results
          path: '**/build/reports/'
```

---

## Additional Resources

- [JUnit 4 Documentation](https://junit.org/junit4/)
- [Mockito Documentation](https://javadoc.io/doc/org.mockito/mockito-core/latest/org/mockito/Mockito.html)
- [Android Testing Guide](https://developer.android.com/training/testing)
- [Wear OS Testing](https://developer.android.com/training/wearables/apps)

---

## Summary

The test suite validates that AttackDetectorService correctly implements:
1. ✓ **Normal Mode**: Exactly 12 readings/minute via 5-second averaging
2. ✓ **Event Mode**: Immediate high-resolution response to critical changes
3. ✓ **Thresholds**: HR ≥5 bpm or SpO₂ ≥3% trigger event mode
4. ✓ **State Management**: Proper baseline tracking and buffer management
5. ✓ **Data Integrity**: Accurate averaging and timestamp precision

**All 14 tests should pass** confirming the hybrid strategy works as specified.
