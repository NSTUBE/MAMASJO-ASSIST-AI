package com.mamasjo.assistai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MamasJoScreen() }
    }
}

@Composable
fun MamasJoScreen() {
    var input by remember { mutableStateOf("") }
    var messages by remember {
        mutableStateOf(listOf("MamasJo Assist AI: Sistem siap. Hubungkan ke Core API untuk mengaktifkan AI."))
    }

    MaterialTheme {
        Scaffold { padding ->
            Column(
                modifier = Modifier.fillMaxSize().padding(padding).padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Text("MamasJo Assist AI", style = MaterialTheme.typography.headlineMedium)
                Text("Personal AI Assistant • Android Starter")
                LazyColumn(modifier = Modifier.weight(1f)) {
                    items(messages) { line ->
                        Text(line, modifier = Modifier.padding(vertical = 6.dp))
                    }
                }
                OutlinedTextField(
                    value = input,
                    onValueChange = { input = it },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Tulis perintah...") }
                )
                Button(
                    onClick = {
                        if (input.isNotBlank()) {
                            messages = messages + listOf(
                                "Anda: $input",
                                "MamasJo Assist AI: Pesan diterima. Integrasi API belum diaktifkan."
                            )
                            input = ""
                        }
                    },
                    modifier = Modifier.fillMaxWidth()
                ) { Text("Kirim") }
            }
        }
    }
}
