# MamasJo Assist AI

Starter monorepo untuk asisten AI pribadi lintas platform **Android + Windows**, dengan MCP Server yang dapat dihubungkan ke Claude Desktop.

## Struktur
- `mcp-server/`: MCP Server TypeScript melalui stdio, menyediakan tool `mamasjo_status` dan `ask_mamasjo`.
- `core/`: kerangka REST API menggunakan FastAPI.
- `windows/`: antarmuka desktop sederhana berbasis Python Tkinter.
- `android/`: starter layar Android menggunakan Kotlin dan Jetpack Compose.

## Menjalankan dan menguji MCP Server
Persyaratan: Node.js 20+ dan Anthropic API key untuk pemanggilan AI sungguhan.

```bash
cd mcp-server
npm install
cp .env.example .env
# Isi ANTHROPIC_API_KEY di file .env
npm run build
npm test
npm start
```

Smoke test akan menjalankan server sebagai proses lokal, memeriksa daftar tool, dan memanggil `mamasjo_status`. Test tidak memerlukan API key. Untuk menguji jawaban Claude sungguhan, API key valid dan akses API Anthropic diperlukan.

### Menghubungkan ke Claude Desktop (Windows)
1. Pastikan server sudah berhasil di-build.
2. Buka file konfigurasi Claude Desktop melalui Settings > Developer > Edit Config (atau lokasi konfigurasi pengguna Claude Desktop).
3. Tambahkan konfigurasi berikut. Ganti path dengan lokasi absolut folder repo di komputermu:

```json
{
  "mcpServers": {
    "mamasjo-assist-ai": {
      "command": "node",
      "args": ["C:/path/to/MAMASJO-ASSIST-AI/mcp-server/dist/index.js"],
      "env": {
        "ANTHROPIC_API_KEY": "YOUR_ANTHROPIC_API_KEY",
        "MAMASJO_MODEL": "claude-sonnet-5-6"
      }
    }
  }
}
```

4. Simpan file lalu restart Claude Desktop.
5. Buka menu Connectors/tools pada chat dan pastikan `mamasjo_status` serta `ask_mamasjo` muncul.

Jangan commit file `.env`, API key, atau membagikan key melalui chat. Jika key pernah terekspos, cabut dan buat ulang dari konsol Anthropic.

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
pip install -r requirements.txt
uvicorn app:app --reload
```
Health check: `http://127.0.0.1:8000/health`

## Android
Buat proyek baru di Android Studio dengan template Empty Activity, Kotlin, Jetpack Compose, dan Minimum SDK 26. Salin file `android/app/src/main/java/com/mamasjo/assistai/MainActivity.kt` ke proyek tersebut. File Gradle dan wrapper belum disertakan.

## Keamanan dan batasan
- MCP Server hanya menyediakan status dan tanya-jawab teks; tidak mengeksekusi perintah shell atau mengendalikan perangkat.
- Minta persetujuan sebelum tindakan yang mengubah file, pengaturan, akun, atau kondisi perangkat.
- Simpan API key di environment variable/secret manager, bukan source control.
- Starter ini belum siap produksi.

## Roadmap
1. Autentikasi API lokal dan memori yang disetujui pengguna.
2. Input/output suara Android dan pairing aman ke Windows.
3. Tindakan Windows berbasis allowlist dengan konfirmasi eksplisit.
4. Installer, signing, pengujian, dan pipeline rilis.
