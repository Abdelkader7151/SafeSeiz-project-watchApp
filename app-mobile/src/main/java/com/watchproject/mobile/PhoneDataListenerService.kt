package com.watchproject.mobile

import com.google.android.gms.wearable.*
import org.json.JSONObject

class PhoneDataListenerService : WearableListenerService() {
    override fun onDataChanged(dataEvents: DataEventBuffer) {
        for (event in dataEvents) {
            if (event.type == DataEvent.TYPE_CHANGED && event.dataItem.uri.path?.startsWith("/sensor_data") == true) {
                val dataMap = DataMapItem.fromDataItem(event.dataItem).dataMap
                val payload = dataMap.getString("payload") ?: JSONObject().apply {
                    put("hr", dataMap.getString("hr", "0"))
                    put("sentAt", dataMap.getLong("sentAt", System.currentTimeMillis()))
                }.toString()
                PhoneReadingStore.updateFromPayload(payload)
            }
        }
    }

    override fun onMessageReceived(msg: MessageEvent) {
        if (msg.path == "/sensor_update" || msg.path == "/sensor_data") {
            PhoneReadingStore.updateFromPayload(String(msg.data))
        }
    }
}