$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (!(Test-Path ".venv")) { py -m venv .venv }
& .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
if (!(Test-Path ".env")) { Copy-Item ".env.example" ".env"; Write-Host "Isi core/.env dengan API key dan token, lalu jalankan ulang."; notepad ".env"; exit }
uvicorn app:app --host 0.0.0.0 --port 8000
