# Sumber Data — EC2026 Region Blender

## Administrasi
`boundary_region.geojson` dan `districts.geojson` diambil otomatis dari layanan geospasial national geospatial agency, kode kantor wilayah `0000`, EPSG:4326.

- Kabupaten/Kota: `BATASWILAYAH/BATAS_KABKOTA_AR/MapServer/0`
- Kecamatan: `BATASWILAYAH/BATAS_KECAMATAN_AR/MapServer/0`

Layer kecamatan BIG yang digunakan berasal dari geodatabase batas wilayah administrasi nasional edisi Juni 2026.

## OpenStreetMap
Layer berikut diambil dari OpenStreetMap melalui Overpass API:
- `buildings.geojson`
- `roads.geojson`
- `water_coast.geojson`
- `business_poi.geojson`

POI usaha hanya dipakai sebagai marker visual publik. Jangan menyebutnya sebagai jumlah usaha resmi annual economic census.

## Atribusi
Jika hasil dipublikasikan, cantumkan atribusi yang sesuai untuk sumber yang digunakan, termasuk `© OpenStreetMap contributors`.
