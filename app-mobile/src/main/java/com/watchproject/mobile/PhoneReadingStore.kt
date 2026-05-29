package com.watchproject.mobile

import kotlinx.coroutines.flow.*
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.*
import java.util.concurrent.ConcurrentLinkedQueue
import kotlin.math.*

enum class State { NORMAL, WARNING, EVENT }

data class UiState(
    val hr: String = "-", val spo2: String = "-", val accel: String = "-",
    val gyro: String = "-", val timestamp: String = "-", val status: String = "Idle",
    val classification: String = "NORMAL", val lastSavedFile: String = "None",
    val lastError: String = "None"
)

private data class SensorDataPoint(
    val hr: Double, val spo2: Double,
    val ax: Double, val ay: Double, val az: Double,
    val gx: Double, val gy: Double, val gz: Double
)

object PhoneReadingStore {
    private val historyBuffer = ConcurrentLinkedQueue<String>()
    private val eventBuffer = ConcurrentLinkedQueue<String>()
    private val reconnectBuffer = ConcurrentLinkedQueue<String>()

    private val _state = MutableStateFlow(UiState())
    val state = _state.asStateFlow()

    private val windowReadings = mutableListOf<SensorDataPoint>()
    private var windowStartTime: Long = 0
    private var prevReading: SensorDataPoint? = null

    fun updateFromPayload(payload: String) {
        try {
            val json = JSONObject(payload)
            val phoneNow = System.currentTimeMillis()
            val watchTime = json.optLong("sentAt", phoneNow)
            val timeFormatter = SimpleDateFormat("HH:mm:ss", Locale.getDefault())
            val readableTime = timeFormatter.format(Date(watchTime))

            val current = parsePayload(json)
            val classification = detectState(current)
            val isSync = (phoneNow - watchTime) > 15000

            // Update Real-time UI
            _state.update { it.copy(
                hr = current.hr.toInt().toString(),
                spo2 = if (current.spo2 > 0) current.spo2.toInt().toString() else "-",
                accel = json.optString("accel", "-"),
                gyro = json.optString("gyro", "-"),
                timestamp = readableTime,
                classification = classification.name
            )}

            synchronized(windowReadings) {
                val label = if (isSync) "${classification.name}_SYNC" else classification.name

                if (isSync) {
                    // Reconnected data: Save raw (no averaging)
                    historyBuffer.add(formatRow(readableTime, current, label))
                    reconnectBuffer.add(formatRow(readableTime, current, label))
                } else if (classification != State.NORMAL) {
                    // Warning/Event: Flush existing average window, then save raw
                    if (windowReadings.isNotEmpty()) flushAverage(readableTime)
                    val row = formatRow(readableTime, current, label)
                    historyBuffer.add(row)
                    eventBuffer.add(row)
                    windowStartTime = 0
                } else {
                    // Normal State: Calculate 5-second Average
                    if (windowStartTime == 0L) windowStartTime = phoneNow
                    windowReadings.add(current)

                    if (phoneNow - windowStartTime >= 5000) {
                        val avgLabel = timeFormatter.format(Date(windowStartTime + 5000))
                        flushAverage(avgLabel)
                        windowStartTime += 5000
                    }
                }
            }
            prevReading = current
        } catch (e: Exception) { e.printStackTrace() }
    }

    private fun flushAverage(timeLabel: String) {
        if (windowReadings.isEmpty()) return
        val count = windowReadings.size

        val avg = SensorDataPoint(
            hr = windowReadings.map { it.hr }.average(),
            spo2 = windowReadings.map { it.spo2 }.average(),
            ax = windowReadings.sumOf { it.ax } / count,
            ay = windowReadings.sumOf { it.ay } / count,
            az = windowReadings.sumOf { it.az } / count,
            gx = windowReadings.sumOf { it.gx } / count,
            gy = windowReadings.sumOf { it.gy } / count,
            gz = windowReadings.sumOf { it.gz } / count
        )

        historyBuffer.add(formatRow(timeLabel, avg, "NORMAL_AVG"))
        windowReadings.clear()
    }

    private fun formatRow(t: String, r: SensorDataPoint, l: String): String {
        return String.format(Locale.US, "%s,%.1f,%.1f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%s",
            t, r.hr, r.spo2, r.ax, r.ay, r.az, r.gx, r.gy, r.gz, l)
    }

    private fun detectState(curr: SensorDataPoint): State {
        val p = prevReading ?: return State.NORMAL
        val dHR = abs(curr.hr - p.hr)
        val dAccel = abs(sqrt(curr.ax.pow(2)+curr.ay.pow(2)+curr.az.pow(2)) -
                sqrt(p.ax.pow(2)+p.ay.pow(2)+p.az.pow(2)))
        return when {
            dHR >= 20 || dAccel >= 6 -> State.EVENT
            dHR >= 10 || dAccel >= 3 -> State.WARNING
            else -> State.NORMAL
        }
    }

    private fun parsePayload(json: JSONObject): SensorDataPoint {
        val acc = json.optString("accel", "0,0,0").split(",")
        val gyr = json.optString("gyro", "0,0,0").split(",")
        return SensorDataPoint(
            json.optDouble("hr", 0.0), json.optDouble("spo2", 0.0),
            acc.getOrElse(0){"0"}.toDouble(), acc.getOrElse(1){"0"}.toDouble(), acc.getOrElse(2){"0"}.toDouble(),
            gyr.getOrElse(0){"0"}.toDouble(), gyr.getOrElse(1){"0"}.toDouble(), gyr.getOrElse(2){"0"}.toDouble()
        )
    }

    fun drainHistory() = mutableListOf<String>().apply { while(historyBuffer.isNotEmpty()) add(historyBuffer.poll()!!) }
    fun drainEvents() = mutableListOf<String>().apply { while(eventBuffer.isNotEmpty()) add(eventBuffer.poll()!!) }
    fun drainReconnect() = mutableListOf<String>().apply { while(reconnectBuffer.isNotEmpty()) add(reconnectBuffer.poll()!!) }
    fun markSaved(p: String) { _state.update { it.copy(lastSavedFile = p) } }
    fun setError(m: String) { _state.update { it.copy(lastError = m) } }
}