# MamasJo Assist AI — Android

## Build APK
Buka folder `android/` menggunakan Android Studio dengan JDK 17 dan Android SDK 35. Sync Gradle lalu pilih Build > Build APK(s). APK debug tersedia di `app/build/outputs/apk/debug/app-debug.apk`.

## Hubungkan ke Windows
1. Jalankan Core API di PC Windows.
2. Jalankan `ipconfig` dan catat IPv4 PC pada Wi-Fi yang sama.
3. Pada aplikasi Android, buka Pengaturan dan masukkan `http://IP-WINDOWS:8000`.
4. Masukkan token yang sama dengan `MAMASJO_API_TOKEN` di `core/.env`.
5. Simpan dan kirim pesan uji.

Izin internet sudah ditambahkan. HTTP cleartext diaktifkan hanya untuk pengujian LAN lokal. Jangan gunakan konfigurasi HTTP ini untuk server publik; produksi wajib memakai HTTPS.
