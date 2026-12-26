# MamasJo Assist AI

Starter monorepo untuk asisten AI pribadi lintas platform **Android + Windows**, dengan MCP Server yang dapat dihubungkan ke Claude Desktop.

## Struktur
- `mcp-server/`: MCP Server berbasis TypeScript melalui stdio. Menyediakan tool `mamasjo_status` dan `ask_mamasjo` yang menggunakan Anthropic Messages API.
- `core/`: kerangka REST API menggunakan FastAPI.
- `windows/`: antarmuka desktop sederhana berbasis Python Tkinter.
- `android/`: starter layar Android menggunakan Kotlin dan Jetpack Compose.

## Persyaratan
- Node.js 20+
- Python 3.10+
- Android Studio untuk membangun aplikasi Android
- Claude Desktop untuk integrasi MCP lokal
- Anthropic API key untuk mengaktifkan tool `ask_mamasjo`

## Menjalankan MCP Server
```bash
cd mcp-server
npm install
cp .env.example .env
# Isi ANTHROPIC_API_KEY di file .env
npm run build
npm start
```

Contoh konfigurasi Claude Desktop (ganti path dengan lokasi absolut di komputer):
```json
{
  "mcpServers": {
    "mamasjo-assist-ai": {
      "command": "node",
      "args": ["C:/path/to/MAMASJO-ASSIST-AI/mcp-server/dist/index.js"],
      "env": {
        "ANTHROPIC_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```
Jangan pernah commit file `.env` atau membagikan API key.

## Menjalankan Windows Starter
```powershell
cd windows
py -m venv .venv
.venv\Scripts\Activate.ps1
py app.py
```

## Menjalankan Core API
```bash
cd core
py -m venv .venv
# Aktifkan virtual environment
pip install -r requirements.txt
uvicorn app:app --reload
```
Health check: `http://127.0.0.1:8000/health`

## Android
Buat proyek baru di Android Studio:
- Template: Empty Activity
- Bahasa: Kotlin
- UI: Jetpack Compose
- Minimum SDK: 26

Lalu salin `android/app/src/main/java/com/mamasjo/assistai/MainActivity.kt` ke proyek Android tersebut. File Gradle dan wrapper belum disertakan pada starter ini.

## Keamanan
- Minta konfirmasi sebelum tindakan yang mengubah file, pengaturan, akun, atau kondisi perangkat.
- Simpan API key di environment variable atau secret manager, bukan source control.
- Jangan menambahkan eksekusi perintah shell bebas atau kontrol perangkat tanpa allowlist dan persetujuan.
- Starter ini untuk pengembangan awal, belum siap produksi.

## Roadmap
1. Tambahkan autentikasi API lokal dan memori yang disetujui pengguna.
2. Tambahkan input/output suara Android dan pairing aman ke Windows.
3. Tambahkan tindakan Windows berbasis allowlist dengan konfirmasi eksplisit.
4. Tambahkan pengujian, signing, installer, dan pipeline rilis.
