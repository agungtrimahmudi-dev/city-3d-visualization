$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
Write-Host "EC2026 Region - mengambil geodata publik..." -ForegroundColor Cyan
python .\scripts\fetch_region_data.py
if ($LASTEXITCODE -ne 0) {
  Write-Host "Fetcher selesai dengan peringatan. Baca output di atas." -ForegroundColor Yellow
  exit $LASTEXITCODE
}
Write-Host "Semua data utama selesai. Buka folder data di QGIS untuk pengecekan visual." -ForegroundColor Green
