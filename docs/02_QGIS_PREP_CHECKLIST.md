# 02 — QGIS Prep Checklist

## Siapkan di QGIS
- [ ] boundary_region.geojson
- [ ] districts.geojson
- [ ] buildings.geojson
- [ ] roads.geojson
- [ ] water_coast.geojson
- [ ] business_poi.geojson

## Aturan ekspor
- Clip semua layer ke batas Kota Sample City.
- Simpan sebagai GeoJSON.
- Gunakan nama file persis seperti daftar di atas.
- Hilangkan atribut yang tidak perlu.
- Hindari data sensitif atau rahasia.

## Field minimal yang berguna
### districts.geojson
- `name`
- `code` (opsional)

### roads.geojson
- `name` (opsional)
- `highway`

### business_poi.geojson
- `name` (opsional)
- `category`
- `source` (opsional)

## Cek akhir di QGIS
- [ ] Geometry valid
- [ ] Tidak ada layer kosong kecuali memang sengaja
- [ ] Semua layer masih terbuka normal setelah disimpan ulang
