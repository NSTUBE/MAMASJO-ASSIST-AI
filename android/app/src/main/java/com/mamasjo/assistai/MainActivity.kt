package com.mamasjo.assistai

import android.Manifest
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
import android.os.Bundle
import android.speech.RecognizerIntent
import android.content.pm.PackageManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.ContextCompat
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prefs = getSharedPreferences("mamasjo", Context.MODE_PRIVATE)
        setContent { MamasJoScreen(prefs.getString("api_url", "http://192.168.1.10:8000") ?: "",
            prefs.getString("api_token", "") ?: "",
            { url, token -> prefs.edit().putString("api_url", url).putString("api_token", token).apply() }) }
    }
}
private data class ChatLine(val text: String, val mine: Boolean)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MamasJoScreen(initialUrl: String, initialToken: String, saveSettings: (String, String) -> Unit) {
    var apiUrl by remember { mutableStateOf(initialUrl) }
    var token by remember { mutableStateOf(initialToken) }
    var input by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    var showSettings by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf("Atur alamat Core API Windows pada menu pengaturan.") }
    var history by remember { mutableStateOf(emptyList<ChatLine>()) }
    val scope = rememberCoroutineScope()
    val context = LocalContext.current
    val speechResult = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        if (result.resultCode == android.app.Activity.RESULT_OK) {
            val spoken = result.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()
            if (!spoken.isNullOrBlank()) input = spoken
        }
    }
    val micPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) {
            val speechIntent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE, "id-ID")
                putExtra(RecognizerIntent.EXTRA_PROMPT, "Ucapkan perintah untuk MamasJo")
            }
            try { speechResult.launch(speechIntent) } catch (_: Exception) {
                Toast.makeText(context, "Layanan pengenalan suara tidak tersedia.", Toast.LENGTH_SHORT).show()
            }
        }
    }
    fun openAllowedApp(packageName: String, label: String) {
        try {
            val launch = context.packageManager.getLaunchIntentForPackage(packageName)
            if (launch != null) context.startActivity(launch)
            else Toast.makeText(context, "$label belum terpasang atau tidak tersedia.", Toast.LENGTH_SHORT).show()
        } catch (_: Exception) { Toast.makeText(context, "Tidak dapat membuka $label.", Toast.LENGTH_SHORT).show() }
    }
    val client = remember { OkHttpClient.Builder().callTimeout(90, TimeUnit.SECONDS).build() }
    MaterialTheme(colorScheme = darkColorScheme(primary = Color(0xFF60A5FA), background = Color(0xFF0B1220), surface = Color(0xFF172235))) {
        Scaffold(topBar = { TopAppBar(title = { Column { Text("MamasJo Assist AI"); Text(status, style = MaterialTheme.typography.labelSmall) } },
            actions = { TextButton(onClick = { showSettings = true }) { Text("Pengaturan") } }) }) { padding ->
            Column(Modifier.fillMaxSize().background(Color(0xFF0B1220)).padding(padding).padding(14.dp)) {
                Text("Akses cepat aplikasi", color = Color.LightGray, style = MaterialTheme.typography.labelMedium)
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    TextButton(onClick = { openAllowedApp("com.android.chrome", "Chrome") }) { Text("Chrome") }
                    TextButton(onClick = { openAllowedApp("com.whatsapp", "WhatsApp") }) { Text("WhatsApp") }
                    TextButton(onClick = { openAllowedApp("com.google.android.youtube", "YouTube") }) { Text("YouTube") }
                    TextButton(onClick = { openAllowedApp("com.google.android.apps.maps", "Maps") }) { Text("Maps") }
                }
                LazyColumn(Modifier.weight(1f).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    if (history.isEmpty()) item { Text("Halo! Saya MamasJo. Hubungkan ke Core API Windows untuk mulai bertanya.", color = Color.LightGray) }
                    items(history) { line ->
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = if (line.mine) Arrangement.End else Arrangement.Start) {
                            Text(line.text, Modifier.widthIn(max = 310.dp).background(if (line.mine) Color(0xFF1D4ED8) else Color(0xFF1E293B), RoundedCornerShape(14.dp)).padding(12.dp), color = Color.White)
                        }
                    }
                    if (busy) item { CircularProgressIndicator(Modifier.size(22.dp)) }
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    OutlinedTextField(value = input, onValueChange = { input = it }, modifier = Modifier.weight(1f), placeholder = { Text("Tulis pesan...") }, maxLines = 4)
                    Spacer(Modifier.width(8.dp))
                    TextButton(enabled = !busy, onClick = {
                        if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                            val speechIntent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                                putExtra(RecognizerIntent.EXTRA_LANGUAGE, "id-ID")
                                putExtra(RecognizerIntent.EXTRA_PROMPT, "Ucapkan perintah untuk MamasJo")
                            }
                            try { speechResult.launch(speechIntent) } catch (_: Exception) {
                                Toast.makeText(context, "Layanan pengenalan suara tidak tersedia.", Toast.LENGTH_SHORT).show()
                            }
                        } else micPermission.launch(Manifest.permission.RECORD_AUDIO)
                    }) { Text("🎙") }
                    Button(enabled = !busy && input.isNotBlank(), onClick = {
                        val prompt = input.trim()
                        input = ""
                        val localApps = mapOf(
                            "buka chrome" to ("com.android.chrome" to "Chrome"),
                            "buka whatsapp" to ("com.whatsapp" to "WhatsApp"),
                            "buka youtube" to ("com.google.android.youtube" to "YouTube"),
                            "buka maps" to ("com.google.android.apps.maps" to "Maps")
                        )
                        val localApp = localApps[prompt.lowercase()]
                        if (localApp != null) {
                            history = history + listOf(ChatLine(prompt, true), ChatLine("Menjalankan perintah: membuka ${localApp.second}.", false))
                            openAllowedApp(localApp.first, localApp.second)
                            return@Button
                        }
                        val windowsApps = mapOf(
                            "buka kalkulator di windows" to "calculator",
                            "buka notepad di windows" to "notepad",
                            "buka explorer di windows" to "explorer",
                            "buka paint di windows" to "paint",
                            "buka task manager di windows" to "task_manager"
                        )
                        val windowsTarget = windowsApps[prompt.lowercase()]
                        if (windowsTarget != null) {
                            history = history + ChatLine(prompt, true)
                            busy = true
                            scope.launch {
                                try {
                                    val resultText = withContext(Dispatchers.IO) {
                                        val body = JSONObject().put("action", "open_app").put("target", windowsTarget).toString().toRequestBody("application/json".toMediaType())
                                        val builder = Request.Builder().url(apiUrl.trimEnd('/') + "/device/command").post(body)
                                        if (token.isNotBlank()) builder.addHeader("Authorization", "Bearer $token")
                                        client.newCall(builder.build()).execute().use { response ->
                                            val result = JSONObject(response.body?.string() ?: "{}")
                                            if (!response.isSuccessful) throw Exception(result.optString("detail", "HTTP " + response.code))
                                            result.optString("message", "Perintah Windows dikirim.")
                                        }
                                    }
                                    history = history + ChatLine(resultText, false)
                                } catch (e: Exception) {
                                    history = history + ChatLine("Perintah Windows gagal: ${e.message}", false)
                                } finally { busy = false }
                            }
                            return@Button
                        }
                        history = history + ChatLine(prompt, true)
                        busy = true
                        scope.launch {
                            try {
                                val reply = withContext(Dispatchers.IO) {
                                    val prior = history.dropLast(1).takeLast(20)
                                    val historyJson = org.json.JSONArray()
                                    prior.forEach { line ->
                                        historyJson.put(JSONObject().put("role", if (line.mine) "user" else "assistant").put("content", line.text))
                                    }
                                    val body = JSONObject().put("message", prompt).put("history", historyJson).toString().toRequestBody("application/json".toMediaType())
                                    val builder = Request.Builder().url(apiUrl.trimEnd('/') + "/chat").post(body)
                                    if (token.isNotBlank()) builder.addHeader("Authorization", "Bearer $token")
                                    client.newCall(builder.build()).execute().use { response ->
                                        val result = JSONObject(response.body?.string() ?: "{}")
                                        if (!response.isSuccessful) throw Exception(result.optString("detail", "HTTP " + response.code))
                                        result.optString("reply", "Tidak ada jawaban.")
                                    }
                                }
                                history = history + ChatLine(reply, false)
                                status = "Terhubung • AI aktif"
                            } catch (e: Exception) {
                                history = history + ChatLine("Gagal: ${e.message}. Periksa URL, token, dan koneksi Wi-Fi.", false)
                                status = "Koneksi gagal"
                            } finally { busy = false }
                        }
                    }) { Text("Kirim") }
                }
            }
        }
        if (showSettings) AlertDialog(onDismissRequest = { showSettings = false }, title = { Text("Pengaturan Core API") },
            text = { Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(apiUrl, { apiUrl = it }, label = { Text("URL server Windows") }, singleLine = true)
                OutlinedTextField(token, { token = it }, label = { Text("Token API (opsional)") }, singleLine = true)
                Text("Contoh: http://192.168.1.20:8000", style = MaterialTheme.typography.bodySmall)
            } }, confirmButton = { TextButton(onClick = { saveSettings(apiUrl, token); status = "Alamat server tersimpan"; showSettings = false }) { Text("Simpan") } },
            dismissButton = { TextButton(onClick = { showSettings = false }) { Text("Batal") } })
    }
}
