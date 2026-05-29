package com.watchproject.wear

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.os.Bundle
import android.util.Log
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import androidx.wear.compose.material3.Button
import androidx.wear.compose.material3.ButtonDefaults
import androidx.wear.compose.material3.Icon
import androidx.wear.compose.material3.MaterialTheme
import androidx.wear.compose.material3.Text
import com.google.android.gms.wearable.PutDataMapRequest
import com.google.android.gms.wearable.Wearable
import com.watchproject.wear.monitor.AttackDetectorService
import kotlinx.coroutines.delay
import org.json.JSONObject
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

class MainActivity : ComponentActivity() {
    private val requestBodySensors =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { /* no-op */ }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        if (checkSelfPermissionCompat(Manifest.permission.BODY_SENSORS) != PackageManager.PERMISSION_GRANTED) {
            requestBodySensors.launch(Manifest.permission.BODY_SENSORS)
        }
        ContextCompat.startForegroundService(
            this,
            Intent(this, AttackDetectorService::class.java)
        )

        setContent {
            WearApp()
        }
    }

    @Composable
    private fun WearApp() {
        MaterialTheme {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(MaterialTheme.colorScheme.background),
                contentAlignment = Alignment.Center
            ) {
                var showSos by remember { mutableStateOf(false) }
                var showSensors by remember { mutableStateOf(false) }
                val status = remember { mutableStateOf("Ready") }
                val accel = remember { mutableStateOf<FloatArray?>(null) }
                val gyro = remember { mutableStateOf<FloatArray?>(null) }
                val heartRate = remember { mutableStateOf<Float?>(null) }
                val spo2 = remember { mutableStateOf<Float?>(null) }
                val availableCount = remember { mutableStateOf<Int?>(null) }
                var now by remember { mutableStateOf(LocalDateTime.now()) }

                LaunchedEffect(Unit) {
                    while (true) {
                        now = LocalDateTime.now()
                        delay(1000)
                    }
                }

                DisposableEffect(Unit) {
                    val sensorManager = getSystemService(Context.SENSOR_SERVICE) as SensorManager
                    val allSensors = sensorManager.getSensorList(Sensor.TYPE_ALL)
                    availableCount.value = allSensors.size
                    Log.i(TAG, "Available sensors (${allSensors.size}):")
                    for (s in allSensors) {
                        Log.i(TAG, " - ${s.name} (type=${s.type}, vendor=${s.vendor})")
                    }

                    val spo2Sensor = allSensors.firstOrNull { sensor ->
                        val name = sensor.name.lowercase()
                        val stringType = (sensor.stringType ?: "").lowercase()
                        name.contains("spo2") ||
                                name.contains("o2") ||
                                name.contains("oxygen") ||
                                sensor.type == 69662 ||
                                stringType.contains("spo2") ||
                                stringType.contains("oxygen")
                    }

                    if (spo2Sensor != null) {
                        Log.i(TAG, "SpO2-like sensor found: ${spo2Sensor.name} (type=${spo2Sensor.type})")
                    } else {
                        Log.i(TAG, "SpO2-like sensor not found on this watch.")
                    }

                    val listener = object : SensorEventListener {
                        override fun onSensorChanged(event: SensorEvent) {
                            when (event.sensor.type) {
                                Sensor.TYPE_ACCELEROMETER -> accel.value = event.values.clone()
                                Sensor.TYPE_GYROSCOPE -> gyro.value = event.values.clone()
                                Sensor.TYPE_HEART_RATE -> heartRate.value = event.values.firstOrNull()
                                spo2Sensor?.type -> spo2.value = event.values.firstOrNull()
                            }
                        }

                        override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit
                    }

                    val accelSensor = sensorManager.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
                    val gyroSensor = sensorManager.getDefaultSensor(Sensor.TYPE_GYROSCOPE)
                    val hrSensor = sensorManager.getDefaultSensor(Sensor.TYPE_HEART_RATE)

                    val motionRate = SensorManager.SENSOR_DELAY_NORMAL
                    val vitalRate = SensorManager.SENSOR_DELAY_NORMAL
                    accelSensor?.also { sensorManager.registerListener(listener, it, motionRate) }
                    gyroSensor?.also { sensorManager.registerListener(listener, it, motionRate) }
                    hrSensor?.also { sensorManager.registerListener(listener, it, vitalRate) }
                    spo2Sensor?.also { sensorManager.registerListener(listener, it, vitalRate) }

                    onDispose {
                        sensorManager.unregisterListener(listener)
                    }
                }

                LaunchedEffect(Unit) {
                    while (true) {
                        val a = accel.value
                        val g = gyro.value
                        val hr = heartRate.value
                        val ox = spo2.value
                        Log.i(
                            TAG,
                            "READINGS accel=${a?.joinToString(prefix = "[", postfix = "]") ?: "-"} " +
                                    "gyro=${g?.joinToString(prefix = "[", postfix = "]") ?: "-"} " +
                                    "hr=${hr ?: "-"} " +
                                    "spo2=${ox ?: "-"}"
                        )
                        delay(5000)
                    }
                }

                LaunchedEffect(Unit) {
                    status.value = "Background service syncing every 5s"
                }

                when {
                    showSensors -> {
                        SensorScreen(
                            status = status.value,
                            sensorCount = availableCount.value,
                            accel = accel.value?.fmt3() ?: "-",
                            gyro = gyro.value?.fmt3() ?: "-",
                            hr = heartRate.value?.toInt()?.toString() ?: "-",
                            spo2 = spo2.value?.toInt()?.toString() ?: "-",
                            onBack = { showSensors = false }
                        )
                    }
                    showSos -> {
                        SosScreen(now = now, onCancel = { showSos = false })
                    }
                    else -> {
                        MainDashboardScreen(
                            now = now,
                            hr = heartRate.value?.toInt()?.toString() ?: "--",
                            spo2 = spo2.value?.toInt()?.toString() ?: "--",
                            onSos = { showSos = true },
                            onOpenSensors = {
                                status.value = "Logging to Logcat"
                                showSensors = true
                            }
                        )
                    }
                }
            }
        }
    }

    @Composable
    private fun MainDashboardScreen(
        now: LocalDateTime,
        hr: String,
        spo2: String,
        onSos: () -> Unit,
        onOpenSensors: () -> Unit
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(Color.White)
                .padding(12.dp),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                "SafeSeiz",
                color = Color(0xFF1A237E),
                fontSize = 26.sp,
                fontWeight = FontWeight.Bold
            )

            Spacer(modifier = Modifier.height(6.dp))
            Row(
                modifier = Modifier
                    .background(Color(0xFFF5F7FF), RoundedCornerShape(12.dp))
                    .padding(horizontal = 10.dp, vertical = 6.dp)
            ) {
                Text("HR: $hr bpm", color = Color.Black, fontSize = 11.sp)
                Spacer(modifier = Modifier.width(10.dp))
                Text("SpO2: $spo2 %", color = Color.Black, fontSize = 11.sp)
            }

            Spacer(modifier = Modifier.height(12.dp))
            Box(
                modifier = Modifier
                    .size(96.dp)
                    .clip(CircleShape)
                    .background(Color.Red)
                    .clickable(onClick = onSos),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = "SOS",
                    color = Color.White,
                    fontWeight = FontWeight.ExtraBold,
                    fontSize = 24.sp
                )
            }

            Spacer(modifier = Modifier.height(10.dp))
            Button(
                onClick = onOpenSensors,
                modifier = Modifier.size(42.dp),
                shape = CircleShape,
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF1A237E))
            ) {
                Icon(
                    painter = painterResource(id = android.R.drawable.ic_menu_compass),
                    contentDescription = "Sensors",
                    tint = Color.White
                )
            }

        }
    }

    @Composable
    private fun SosScreen(now: LocalDateTime, onCancel: () -> Unit) {
        var countdown by remember { mutableStateOf(3) }
        LaunchedEffect(Unit) {
            while (countdown > 0) {
                delay(1000)
                countdown--
            }
        }

        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
            Column(
                modifier = Modifier.alpha(0.2f),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Text(now.format(DateTimeFormatter.ofPattern("EEE d")), color = Color(0xFF1A237E))
                Text(now.format(DateTimeFormatter.ofPattern("h:mm a")), color = Color(0xFF1A237E), fontSize = 24.sp)
                Box(modifier = Modifier.size(84.dp).background(Color.Red, CircleShape))
            }

            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth(0.9f)
                        .background(Color(0xFFFFEBEE), RoundedCornerShape(12.dp))
                        .border(1.dp, Color(0xFFD32F2F), RoundedCornerShape(12.dp))
                        .padding(12.dp)
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.fillMaxWidth()) {
                        Text("Sending SOS", color = Color(0xFFD32F2F), fontWeight = FontWeight.Bold, fontSize = 16.sp)
                        Text("$countdown Seconds", color = Color(0xFFD32F2F))
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))
                Button(
                    onClick = onCancel,
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFD32F2F))
                ) {
                    Text("Cancel", color = Color.White)
                }
            }
        }
    }

    @Composable
    private fun SensorScreen(
        status: String,
        sensorCount: Int?,
        accel: String,
        gyro: String,
        hr: String,
        spo2: String,
        onBack: () -> Unit
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(12.dp),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text("Sensors")
            Text("Status: $status", fontSize = 10.sp)
            Text("Sensors: ${sensorCount ?: "-"}", fontSize = 10.sp)
            Spacer(modifier = Modifier.height(6.dp))
            Text("Accel: $accel", fontSize = 10.sp)
            Text("Gyro: $gyro", fontSize = 10.sp)
            Text("HR: $hr", fontSize = 10.sp)
            Text("SpO2: $spo2", fontSize = 10.sp)
            Spacer(modifier = Modifier.height(8.dp))
            Button(onClick = onBack) {
                Text("Back")
            }
        }
    }

    private fun buildSensorPayload(
        heartRate: Float?,
        spo2: Float?,
        accel: FloatArray?,
        gyro: FloatArray?
    ): String {
        return JSONObject().apply {
            put("hr", heartRate?.toInt()?.toString() ?: "-")
            put("spo2", spo2?.toInt()?.toString() ?: "-")
            put("accel", accel?.fmt3() ?: "-")
            put("gyro", gyro?.fmt3() ?: "-")
            put("sentAt", LocalDateTime.now().toString())
        }.toString()
    }

    private fun sendToPhone(payload: String, onResult: (String) -> Unit) {
        val nodeClient = Wearable.getNodeClient(this)
        val messageClient = Wearable.getMessageClient(this)

        nodeClient.connectedNodes
            .addOnSuccessListener { nodes ->
                if (nodes.isEmpty()) {
                    onResult("No connected phone found")
                    Log.w("WATCH_TX", "No connected nodes. Payload not sent.")
                    return@addOnSuccessListener
                }

                var sentCount = 0
                nodes.forEach { node ->
                    messageClient.sendMessage(node.id, SENSOR_UPDATE_PATH, payload.toByteArray())
                        .addOnSuccessListener {
                            sentCount += 1
                            Log.i("WATCH_TX", "Sent to node ${node.displayName}: $payload")
                            if (sentCount == nodes.size) {
                                onResult("Sent to $sentCount phone node(s)")
                            }
                        }
                        .addOnFailureListener { error ->
                            Log.e("WATCH_TX", "Failed to send to ${node.displayName}", error)
                            onResult("Send failed: ${error.message}")
                        }
                }
            }
            .addOnFailureListener { error ->
                Log.e("WATCH_TX", "Could not fetch connected nodes", error)
                onResult("Connection error: ${error.message}")
            }
    }

    private fun syncDataItem(payload: String, onResult: (String) -> Unit) {
        val mapRequest = PutDataMapRequest.create("$SENSOR_DATA_PATH/${System.currentTimeMillis()}").apply {
            dataMap.putString("payload", payload)
            runCatching { JSONObject(payload) }.onSuccess { json ->
                dataMap.putString("hr", json.optString("hr", "-"))
                dataMap.putString("spo2", json.optString("spo2", "-"))
                dataMap.putString("accel", json.optString("accel", "-"))
                dataMap.putString("gyro", json.optString("gyro", "-"))
                dataMap.putString("sentAt", json.optString("sentAt", "-"))
            }
        }

        Wearable.getDataClient(this)
            .putDataItem(mapRequest.asPutDataRequest().setUrgent())
            .addOnSuccessListener {
                Log.i("WATCH_TX", "DataItem synced: $payload")
                onResult("DataItem synced")
            }
            .addOnFailureListener { error ->
                Log.e("WATCH_TX", "DataItem sync failed", error)
                onResult("DataItem failed: ${error.message}")
            }
    }

    private fun checkSelfPermissionCompat(permission: String): Int {
        return if (android.os.Build.VERSION.SDK_INT >= 23) checkSelfPermission(permission)
        else PackageManager.PERMISSION_GRANTED
    }

    private fun FloatArray.fmt3(): String {
        fun f(x: Float) = ((x * 1000).toInt() / 1000f).toString()
        val x = getOrNull(0)
        val y = getOrNull(1)
        val z = getOrNull(2)
        return "[${x?.let(::f) ?: "-"}, ${y?.let(::f) ?: "-"}, ${z?.let(::f) ?: "-"}]"
    }

    private fun FloatArray.getOrNull(i: Int): Float? = if (i in indices) this[i] else null

    companion object {
        private const val TAG = "WatchSensors"
        private const val SENSOR_UPDATE_PATH = "/sensor_update"
        private const val SENSOR_DATA_PATH = "/sensor_data"
    }
}