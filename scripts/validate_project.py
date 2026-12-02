from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
required = {
    'data': [
        'boundary_region.geojson',
        'districts.geojson',
        'buildings.geojson',
        'roads.geojson',
        'water_coast.geojson',
        'business_poi.geojson',
    ],
    'assets': [
        'logo_ec2026.png',
    ],
}

report = {'missing': [], 'present': []}

for folder, items in required.items():
    for item in items:
        path = ROOT / folder / item
        if path.exists():
            report['present'].append(str(path.relative_to(ROOT)))
        else:
            report['missing'].append(str(path.relative_to(ROOT)))

print('=== PROJECT VALIDATION ===')
print('Present:')
for p in report['present']:
    print('  OK  ', p)
print('Missing:')
for p in report['missing']:
    print('  MISS', p)

out = ROOT / 'docs' / 'validation_report.json'
out.write_text(json.dumps(report, indent=2), encoding='utf-8')
print('\nSaved report to:', out)
