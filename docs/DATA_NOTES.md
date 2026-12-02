# Data Notes

## Saran layer

### boundary_region.geojson
Satu polygon/multipolygon batas Kota Sample City.

### districts.geojson
Polygon kecamatan untuk pembagian wilayah visual.
Field yang berguna bila tersedia: `name`, `code`.

### buildings.geojson
Footprint bangunan publik/OSM. Hindari membawa atribut pribadi yang tidak diperlukan.

### roads.geojson
Jaringan jalan. Field yang berguna bila tersedia: `highway`, `name`.

### water_coast.geojson
Garis pantai, laut, sungai, atau area air relevan.

### business_poi.geojson
POI usaha publik untuk marker visual, bukan angka resmi EC2026.
Field minimal yang disarankan: `name`, `category`, `source`.

## CRS
Boleh simpan GeoJSON dalam EPSG:4326 selama proses impor mengonversi koordinat ke sistem lokal Blender dengan benar.
