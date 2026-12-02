# 07 — Isi Folder Data dengan Satu Perintah

## Cara paling mudah
Di Windows PowerShell, buka folder project lalu jalankan:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\fetch_all_data.ps1
```

Atau langsung:

```powershell
python .\scripts\fetch_region_data.py
```

Fetcher akan membuat:
- `data/boundary_region.geojson`
- `data/districts.geojson`
- `data/buildings.geojson`
- `data/roads.geojson`
- `data/water_coast.geojson`
- `data/business_poi.geojson`
- `data/SOURCE_MANIFEST.json`

## Setelah selesai
Buka keenam GeoJSON tersebut di QGIS dan cek secara visual. Untuk eksperimen Blender, jangan masukkan mikrodata/responden Office.

## Jika Overpass sedang sibuk
Script otomatis mencoba beberapa public Overpass endpoint. Jalankan ulang nanti hanya bila seluruh endpoint gagal.
