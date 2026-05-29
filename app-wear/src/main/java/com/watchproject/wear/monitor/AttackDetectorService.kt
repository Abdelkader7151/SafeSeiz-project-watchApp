package com.watchproject.wear.monitor

import android.app.*
import android.content.Context
import android.content.Intent
import android.hardware.*
import android.os.IBinder
import android.os.PowerManager
import androidx.core.app.NotificationCompat
import com.google.android.gms.wearable.PutDataMapRequest
import com.google.android.gms.wearable.Wearable
import org.json.JSONObject
import java.util.*

class AttackDetectorService : Service(), SensorEventListener {
    private lateinit var sensorManager: SensorManager
    private var wakeLock: PowerManager.WakeLock? = null

    private var heartRate = 0f
    private var accelStr = "0,0,0"
    private var gyroStr = "0,0,0"
    private var spo2Value = 0f

    private var lastSyncTime = 0L

    override fun onCreate() {
        super.onCreate()

        // 1. Initialize WakeLock to keep CPU running when screen is dark
        val powerManager = getSystemService(Context.POWER_SERVICE) as PowerManager
        wakeLock = powerManager.newWakeLock(
            PowerManager.PARTIAL_WAKE_LOCK,
            "SafeSeiz:SensorWakeLock"
        )
        wakeLock?.acquire()

        sensorManager = getSystemService(SENSOR_SERVICE) as SensorManager
        registerAllSensors()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        createNotificationChannel()

        // 2. Build a persistent notification (Mandatory for background apps)
        val notification = NotificationCompat.Builder(this, "monitor")
            .setContentTitle("SafeSeiz Monitoring")
            .setContentText("Vitals tracking active in background...")
            .setSmallIcon(android.R.drawable.ic_menu_mylocation)
            .setOngoing(true)
            .setCategory(Notification.CATEGORY_SERVICE)
            .build()

        // Use 'health' type for background sensors on Android 14+
        startForeground(101, notification)

        // 3. START_STICKY tells Android to restart the service if killed for memory
        return START_STICKY
    }

    private fun registerAllSensors() {
        // Use SENSOR_DELAY_NORMAL to prevent battery drain while backgrounded
        val hr = sensorManager.getDefaultSensor(Sensor.TYPE_HEART_RATE)
        sensorManager.registerListener(this, hr, SensorManager.SENSOR_DELAY_NORMAL)

        val acc = sensorManager.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
        sensorManager.registerListener(this, acc, SensorManager.SENSOR_DELAY_NORMAL)

        val gyr = sensorManager.getDefaultSensor(Sensor.TYPE_GYROSCOPE)
        sensorManager.registerListener(this, gyr, SensorManager.SENSOR_DELAY_NORMAL)

        val allSensors = sensorManager.getSensorList(Sensor.TYPE_ALL)
        val spo2Sensor = allSensors.firstOrNull {
            val name = it.name.lowercase()
            name.contains("spo2") || name.contains("oxygen") || name.contains("o2")
        }
        spo2Sensor?.let {
            sensorManager.registerListener(this, it, SensorManager.SENSOR_DELAY_NORMAL)
        }
    }

    override fun onSensorChanged(event: SensorEvent) {
        when (event.sensor.type) {
            Sensor.TYPE_HEART_RATE -> heartRate = event.values[0]
            Sensor.TYPE_ACCELEROMETER -> {
                accelStr = "%.2f,%.2f,%.2f".format(event.values[0], event.values[1], event.values[2])
            }
            Sensor.TYPE_GYROSCOPE -> {
                gyroStr = "%.2f,%.2f,%.2f".format(event.values[0], event.values[1], event.values[2])
            }
            else -> {
                if (event.sensor.name.lowercase().contains("spo2") ||
                    event.sensor.name.lowercase().contains("oxygen")) {
                    spo2Value = event.values[0]
                }
            }
        }

        val now = System.currentTimeMillis()
        if (now - lastSyncTime > 1000) {
            lastSyncTime = now
            syncToPhone()
        }
    }

    private fun syncToPhone() {
        val now = System.currentTimeMillis()
        val payload = JSONObject().apply {
            put("hr", heartRate.toInt().toString())
            put("spo2", spo2Value.toInt().toString())
            put("accel", accelStr)
            put("gyro", gyroStr)
            put("sentAt", now)
        }.toString()

        val request = PutDataMapRequest.create("/sensor_data/$now").apply {
            dataMap.putString("payload", payload)
            dataMap.putLong("sentAt", now)
            setUrgent() // Forces data sync even if device is in idle mode
        }
        Wearable.getDataClient(this).putDataItem(request.asPutDataRequest())
    }

    override fun onDestroy() {
        // Release the wake lock when the app is manually closed
        wakeLock?.let { if (it.isHeld) it.release() }
        super.onDestroy()
    }

    override fun onAccuracyChanged(s: Sensor?, a: Int) {}
    override fun onBind(i: Intent?): IBinder? = null

    private fun createNotificationChannel() {
        val channel = NotificationChannel("monitor", "SafeSeiz Service", NotificationManager.IMPORTANCE_LOW)
        getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
    }
}
