# MamasJo Assist AI

Asisten AI lintas perangkat dengan satu backend bersama untuk **Windows desktop, Android, dan Claude Desktop melalui MCP**.

## Arsitektur
- `core/`: FastAPI + Anthropic API. Satu-satunya komponen yang menyimpan API key AI.
- `windows/`: aplikasi chat desktop Tkinter dengan tombol kendali aman untuk Calculator, Notepad, Explorer, Paint, dan Task Manager.
- `android/`: aplikasi Kotlin/Jetpack Compose dengan tombol peluncur Chrome, WhatsApp, YouTube, dan Maps.
- `mcp-server/`: adapter MCP stdio untuk Claude Desktop; meneruskan permintaan ke Core API.

## Persiapan satu kali
1. Pasang Python 3.11+ dan Node.js 20+ pada PC Windows.
2. Salin `core/.env.example` menjadi `core/.env`.
3. Isi `ANTHROPIC_API_KEY`, pilih model yang tersedia pada akun API, dan buat token acak panjang untuk `MAMASJO_API_TOKEN`.
4. Simpan file. Jangan pernah commit `.env` atau membagikan API key.

## Jalankan Core API (Windows)
Buka PowerShell:
```powershell
cd core
.\run-windows.ps1
```
Jika pertama kali, script membuat virtual environment, memasang dependensi, dan membuka file konfigurasi. Setelah diisi, jalankan ulang script. Tes di browser: `http://127.0.0.1:8000/health`.

## Jalankan aplikasi Windows
Buka PowerShell kedua:
```powershell
cd windows
Copy-Item .env.example .env
# Isi MAMASJO_API_TOKEN dengan token yang sama dari core/.env
.\run-windows.ps1
```

## Jalankan Android
1. Buka folder `android/` di Android Studio (JDK 17, Android SDK 35).
2. Sync Gradle dan Build > Build APK(s).
3. Install APK debug di HP.
4. Pastikan PC dan HP terhubung ke Wi-Fi yang sama.
5. Buka Pengaturan aplikasi, isi URL `http://IP-WINDOWS:8000` dan token API yang sama.
6. Kirim pertanyaan untuk menguji koneksi dan jawaban AI.

Untuk menemukan IP Windows, jalankan `ipconfig` dan gunakan IPv4 adapter Wi-Fi. Izinkan Python/Uvicorn pada Windows Firewall untuk jaringan Private bila diminta.

## Hubungkan Claude Desktop (MCP)
Build adapter:
```powershell
cd mcp-server
npm install
npm run build
npm test
```
Atur Claude Desktop MCP server agar menjalankan `node` dengan argumen absolut menuju `mcp-server/dist/index.js`. Environment yang diperlukan:
- `MAMASJO_API_URL=http://127.0.0.1:8000`
- `MAMASJO_API_TOKEN=token-yang-sama-dengan-core`

Tool tersedia: `mamasjo_status` dan `ask_mamasjo`.

## Pengujian otomatis
`mcp-server` memiliki smoke test. Android dan Windows harus diuji pada perangkat/OS target. GitHub Actions workflow akan menyiapkan build Android dan validasi Python/MCP.

## Kendali perangkat tahap awal
- Windows: membuka aplikasi yang masuk allowlist (Calculator, Notepad, Explorer, Paint, Task Manager, Settings) dan membuka URL HTTP/HTTPS.
- Android: membuka Chrome, WhatsApp, YouTube, dan Maps yang terpasang.
- Endpoint kendali perangkat wajib memakai MAMASJO_API_TOKEN; server menolak kendali jika token belum dikonfigurasi.
- Ini adalah kendali eksplisit berbasis tombol/API, bukan kontrol semua aplikasi atau otomatisasi layar penuh. Aksi lain harus ditambahkan satu per satu dengan izin Android/Windows yang sesuai.

## Keamanan dan batasan
- API key Anthropic hanya berada di `core/.env` pada PC host.
- Token API melindungi endpoint bila dikonfigurasi.
- HTTP hanya untuk LAN privat saat pengujian. Untuk akses internet/antarjaringan gunakan HTTPS, firewall, autentikasi kuat, dan hosting backend.
- Belum ada akses universal ke semua aplikasi, input layar, file, mikrofon, kamera, SMS, panggilan, atau pengaturan perangkat. Fitur tersebut memerlukan modul terpisah dan izin eksplisit.
- Jangan membuka port 8000 ke internet secara langsung.

## Struktur
```
core/       FastAPI + Anthropic
windows/    Desktop client
android/    Kotlin Android app
mcp-server/ MCP adapter for Claude Desktop
```
