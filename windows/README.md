# MamasJo Assist AI — Windows

## Menjalankan dari source
1. Pasang Python 3.11+.
2. Salin `.env.example` menjadi `.env`.
3. Isi `MAMASJO_API_TOKEN` sama persis dengan token pada `core/.env`.
4. Jalankan PowerShell: `./run-windows.ps1`.

## Aplikasi EXE
GitHub Actions membangun executable Windows `MamasJoAssistAI.exe`. Unduh artifact `mamasjo-assist-ai-windows` dari tab Actions. Letakkan file konfigurasi `.env` di folder yang sama dengan EXE (salin dari `.env.example`, lalu isi token).

Core API tetap harus aktif pada PC. Jalankan `core/run-windows.ps1` lebih dulu. EXE desktop adalah klien antarmuka, bukan server AI.
