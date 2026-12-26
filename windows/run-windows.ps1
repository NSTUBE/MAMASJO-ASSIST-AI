$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (!(Test-Path ".venv")) { py -m venv .venv }
& .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
if (!(Test-Path ".env")) { Copy-Item ".env.example" ".env"; Write-Host "Isi windows/.env dengan token Core API."; notepad ".env"; exit }
python app.py
