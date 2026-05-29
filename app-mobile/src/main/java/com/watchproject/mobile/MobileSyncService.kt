package com.watchproject.mobile

import android.app.*
import android.content.Intent
import androidx.core.app.NotificationCompat
import kotlinx.coroutines.*
import java.io.File
import java.text.SimpleDateFormat
import java.util.*

class MobileSyncService : Service() {
    private val scope = CoroutineScope(Dispatchers.IO + SupervisorJob())

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val chan = NotificationChannel("sync", "SafeSeiz", NotificationManager.IMPORTANCE_LOW)
        getSystemService(NotificationManager::class.java).createNotificationChannel(chan)
        startForeground(1, NotificationCompat.Builder(this, "sync")
            .setContentTitle("SafeSeiz Monitoring Active")
            .setSmallIcon(android.R.drawable.stat_notify_sync).build())

        scope.launch {
            while (isActive) {
                delay(30000) // Check every 30 seconds
                save(PhoneReadingStore.drainHistory(), "readings")
                save(PhoneReadingStore.drainEvents(), "critical_events")
                save(PhoneReadingStore.drainReconnect(), "reconnect")
            }
        }
        return START_STICKY
    }

    private fun save(lines: List<String>, prefix: String) {
        if (lines.isEmpty()) return
        try {
            val folder = File(getExternalFilesDir(null), "readings").apply { if (!exists()) mkdirs() }
            val file = File(folder, "${prefix}_${SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())}.csv")

            // FIXED HEADER: 10 distinct columns
            if (!file.exists()) {
                file.writeText("time_hms,heart_rate,spo2,acc_x,acc_y,acc_z,gyro_x,gyro_y,gyro_z,label\n")
            }

            file.appendText(lines.joinToString("\n") + "\n")

            if (prefix == "readings") PhoneReadingStore.markSaved(file.absolutePath)
        } catch (e: Exception) {
            PhoneReadingStore.setError("Save failed: ${e.message}")
        }
    }

    override fun onBind(intent: Intent?) = null
    override fun onDestroy() { scope.cancel() }
}