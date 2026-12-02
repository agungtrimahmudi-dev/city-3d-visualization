from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "_raw_cache"
DATA.mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)

USER_AGENT = "EC2026-Sample City-Blender-Experiment/1.0 (public geodata fetcher)"
DEFAULT_REGION_CODE = "0000"  # administrative code of the target region
REGION_NAME = "Region"  # display name used to match the OSM boundary relation  # administrative code of the target region

BIG_BOUNDARY = (
    "https://geoservices.big.go.id/rbi/rest/services/"
    "BATASWILAYAH/BATAS_KABKOTA_AR/MapServer/0/query"
)
BIG_DISTRICTS = (
    "https://geoservices.big.go.id/rbi/rest/services/"
    "BATASWILAYAH/BATAS_KECAMATAN_AR/MapServer/0/query"
)

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]


def http_json(url: str, *, params: dict[str, str] | None = None,
              post_data: str | None = None, timeout: int = 360) -> Any:
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    data = None
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if post_data is not None:
        data = urllib.parse.urlencode({"data": post_data}).encode("utf-8")
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        payload = r.read()
    return json.loads(payload.decode("utf-8"))


def write_json(path: Path, obj: Any) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def normalize_feature_collection(obj: Any) -> dict[str, Any]:
    if isinstance(obj, dict) and obj.get("type") == "FeatureCollection":
        return obj
    if isinstance(obj, dict) and obj.get("type") == "Feature":
        return {"type": "FeatureCollection", "features": [obj]}
    raise ValueError("Response bukan GeoJSON FeatureCollection/Feature")


def fetch_big_layer(endpoint: str, where: str, out_path: Path) -> dict[str, Any]:
    print(f"[BIG] Mengambil {out_path.name} ...")
    obj = http_json(endpoint, params={
        "where": where,
        "outFields": "NAMOBJ,KDCPUM,KDCKAB,WADMKC,WADMKK,WADMPR,LUASWH",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
    })
    fc = normalize_feature_collection(obj)
    if not fc.get("features"):
        raise RuntimeError(f"BIG tidak mengembalikan fitur untuk {out_path.name}")
    write_json(out_path, fc)
    print(f"  OK {len(fc['features'])} feature")
    return fc


def district_name(feature: dict[str, Any]) -> str:
    p = feature.get("properties") or {}
    return str(p.get("WADMKC") or p.get("wadmkc") or p.get("NAMOBJ") or p.get("namobj") or "").strip()


def overpass(query: str, cache_name: str) -> dict[str, Any]:
    cache = RAW / cache_name
    errors: list[str] = []
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            print(f"[OSM] {cache_name} via {endpoint}")
            obj = http_json(endpoint, post_data=query, timeout=420)
            write_json(cache, obj)
            print(f"  OK {len(obj.get('elements', []))} element")
            time.sleep(2)
            return obj
        except Exception as e:
            errors.append(f"{endpoint}: {e}")
            print(f"  gagal: {e}")
    raise RuntimeError("Semua endpoint Overpass gagal:\n" + "\n".join(errors))


def detect_region_relation() -> int:
    query = '''[out:json][timeout:120];
rel["boundary"="administrative"]["name"~"Sample City|Bau-Bau",i];
out ids tags;'''
    obj = overpass(query, "osm_relation_region.json")
    candidates = []
    for el in obj.get("elements", []):
        if el.get("type") != "relation":
            continue
        tags = el.get("tags") or {}
        name = str(tags.get("name", ""))
        admin = str(tags.get("admin_level", ""))
        score = 0
        if REGION_NAME.lower() in name.lower().replace("-", ""):
            score += 10
        if admin == "5":
            score += 5
        if tags.get("boundary") == "administrative":
            score += 3
        candidates.append((score, int(el["id"]), name, admin))
    if not candidates:
        raise RuntimeError("Relation administratif Sample City tidak ditemukan di OSM")
    candidates.sort(reverse=True)
    _, rel_id, name, admin = candidates[0]
    print(f"[OSM] Relation terpilih: {rel_id} | {name} | admin_level={admin}")
    return rel_id


def geom_from_way(el: dict[str, Any], prefer_polygon: bool = False) -> dict[str, Any] | None:
    geom = el.get("geometry") or []
    coords = [[p["lon"], p["lat"]] for p in geom if "lon" in p and "lat" in p]
    if len(coords) < 2:
        return None
    closed = len(coords) >= 4 and coords[0] == coords[-1]
    if prefer_polygon and closed:
        return {"type": "Polygon", "coordinates": [coords]}
    return {"type": "LineString", "coordinates": coords}


def props(el: dict[str, Any], extra: dict[str, Any] | None = None) -> dict[str, Any]:
    tags = dict(el.get("tags") or {})
    out = {
        "osm_id": el.get("id"),
        "osm_type": el.get("type"),
        **tags,
        "source": "OpenStreetMap contributors",
    }
    if extra:
        out.update(extra)
    return out


def ways_to_geojson(obj: dict[str, Any], *, polygon_rule) -> dict[str, Any]:
    feats = []
    for el in obj.get("elements", []):
        if el.get("type") != "way":
            continue
        tags = el.get("tags") or {}
        geom = geom_from_way(el, prefer_polygon=bool(polygon_rule(tags)))
        if geom is None:
            continue
        feats.append({"type": "Feature", "properties": props(el), "geometry": geom})
    return {"type": "FeatureCollection", "features": feats}


def poi_to_geojson(obj: dict[str, Any]) -> dict[str, Any]:
    feats = []
    for el in obj.get("elements", []):
        tags = el.get("tags") or {}
        if el.get("type") == "node":
            lon, lat = el.get("lon"), el.get("lat")
        else:
            c = el.get("center") or {}
            lon, lat = c.get("lon"), c.get("lat")
        if lon is None or lat is None:
            continue
        category = None
        for key in ("shop", "office", "craft", "amenity", "tourism"):
            if key in tags:
                category = f"{key}:{tags[key]}"
                break
        feats.append({
            "type": "Feature",
            "properties": props(el, {"category": category or "business_poi"}),
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
        })
    return {"type": "FeatureCollection", "features": feats}


def fetch_osm_layers(rel_id: int) -> None:
    prefix = f'''[out:json][timeout:300];\nrel({rel_id});\nmap_to_area->.a;\n'''

    buildings = overpass(prefix + '''way["building"](area.a);\nout tags geom qt;''', "osm_buildings_raw.json")
    fc = ways_to_geojson(buildings, polygon_rule=lambda tags: True)
    write_json(DATA / "buildings.geojson", fc)
    print(f"[WRITE] buildings.geojson: {len(fc['features'])} feature")

    roads = overpass(prefix + '''way["highway"](area.a);\nout tags geom qt;''', "osm_roads_raw.json")
    fc = ways_to_geojson(roads, polygon_rule=lambda tags: False)
    write_json(DATA / "roads.geojson", fc)
    print(f"[WRITE] roads.geojson: {len(fc['features'])} feature")

    water = overpass(prefix + '''(
  way["natural"="coastline"](area.a);
  way["natural"="water"](area.a);
  way["waterway"](area.a);
  way["landuse"="reservoir"](area.a);
);\nout tags geom qt;''', "osm_water_raw.json")
    fc = ways_to_geojson(
        water,
        polygon_rule=lambda tags: tags.get("natural") == "water" or tags.get("landuse") == "reservoir",
    )
    write_json(DATA / "water_coast.geojson", fc)
    print(f"[WRITE] water_coast.geojson: {len(fc['features'])} feature")

    poi = overpass(prefix + '''(
  nwr["shop"](area.a);
  nwr["office"](area.a);
  nwr["craft"](area.a);
  nwr["amenity"~"marketplace|restaurant|cafe|fast_food|bank|pharmacy|clinic|fuel|car_wash|cinema"](area.a);
  nwr["tourism"~"hotel|guest_house"](area.a);
);\nout tags center qt;''', "osm_business_poi_raw.json")
    fc = poi_to_geojson(poi)
    write_json(DATA / "business_poi.geojson", fc)
    print(f"[WRITE] business_poi.geojson: {len(fc['features'])} feature")


def make_manifest() -> None:
    manifest = {
        "project": "EC2026 Region Astra Blender",
        "administrative_code": DEFAULT_REGION_CODE,
        "sources": {
            "boundary_region.geojson": {"provider": "national geospatial agency", "service": BIG_BOUNDARY, "filter": "KDBBPS='0000'", "crs": "EPSG:4326"},
            "districts.geojson": {"provider": "national geospatial agency", "service": BIG_DISTRICTS, "filter": "KDBBPS='0000'", "crs": "EPSG:4326"},
            "buildings.geojson": {"provider": "OpenStreetMap contributors", "via": "Overpass API"},
            "roads.geojson": {"provider": "OpenStreetMap contributors", "via": "Overpass API"},
            "water_coast.geojson": {"provider": "OpenStreetMap contributors", "via": "Overpass API"},
            "business_poi.geojson": {"provider": "OpenStreetMap contributors", "via": "Overpass API", "warning": "Public POI visualization only; not official EC2026 business counts."},
        },
        "attribution": ["national geospatial agency", "© OpenStreetMap contributors (ODbL)"],
    }
    write_json(DATA / "SOURCE_MANIFEST.json", manifest)


def validate() -> bool:
    ok = True
    targets = ["boundary_region.geojson", "districts.geojson", "buildings.geojson", "roads.geojson", "water_coast.geojson", "business_poi.geojson"]
    print("\n=== RINGKASAN DATA ===")
    for name in targets:
        p = DATA / name
        if not p.exists():
            print(f"MISS {name}")
            ok = False
            continue
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            n = len(obj.get("features", []))
            print(f"OK   {name:<28} {n:>7} feature")
            if name in {"boundary_region.geojson", "districts.geojson"} and n == 0:
                ok = False
        except Exception as e:
            print(f"BAD  {name}: {e}")
            ok = False
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch public Sample City geodata for Astra + Blender project")
    parser.add_argument("--admin-only", action="store_true", help="Hanya batas kota + kecamatan BIG")
    parser.add_argument("--osm-only", action="store_true", help="Hanya OSM layers")
    args = parser.parse_args()

    print("EC2026 BAUBAU — PUBLIC GEODATA FETCHER")
    print("Tidak mengambil mikrodata/responden Office.\n")

    if not args.osm_only:
        fetch_big_layer(BIG_BOUNDARY, f"KDBBPS='{DEFAULT_REGION_CODE}'", DATA / "boundary_region.geojson")
        districts = fetch_big_layer(BIG_DISTRICTS, f"KDBBPS='{DEFAULT_REGION_CODE}'", DATA / "districts.geojson")
        names = sorted({district_name(f) for f in districts.get("features", []) if district_name(f)})
        print("[CHECK] Kecamatan BIG:", ", ".join(names))
        if len(districts.get("features", [])) != 8:
            print("[WARN] Jumlah feature kecamatan bukan 8. Cek districts.geojson di QGIS.")

    if not args.admin_only:
        rel_id = detect_region_relation()
        fetch_osm_layers(rel_id)

    make_manifest()
    good = validate()
    print("\nSelesai." if good else "\nSelesai dengan peringatan; cek output di QGIS.")
    return 0 if good else 2


if __name__ == "__main__":
    raise SystemExit(main())
