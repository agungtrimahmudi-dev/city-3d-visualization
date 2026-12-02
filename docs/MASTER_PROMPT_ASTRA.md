# MASTER PROMPT — Astra Blender

Create a polished cinematic 3D visualization of the entire City of Sample City for Office annual economic census.

Use the GeoJSON files in `data/` as the authoritative geometry:
- boundary_region.geojson
- districts.geojson
- buildings.geojson
- roads.geojson
- water_coast.geojson
- business_poi.geojson

## Goal
Create a stylized institutional 3D city-map visualization, not a photorealistic digital twin.

## Build
- Preserve real spatial relationships from the supplied geodata.
- Convert geographic coordinates into a centered local Blender coordinate system.
- Extrude building footprints using varied plausible heights.
- Create clean road geometry and coastline/water areas.
- Use business POIs only as visualization markers; do not fabricate official statistics.
- Optimize aggressively using batching, instancing, Geometry Nodes, or other efficient methods where appropriate.

## Visual direction
- Premium institutional data visualization.
- Dark/navy environment.
- Restrained Office-inspired blue accents.
- Warm gold/orange accents inspired by EC2026 visual identity.
- Clean materials, subtle bloom, professional lighting.
- Readable from aerial and oblique camera angles.

## Animation — around 30 seconds
1. Reveal the outline of Sample City from an aerial view.
2. Reveal main road network progressively.
3. Raise buildings smoothly from the map.
4. Illuminate economic-activity markers across the city.
5. Send subtle data pulses through roads/districts.
6. Pull camera back to reveal the complete city form.
7. Finish with the provided official asset and title: `SENSUS EKONOMI 2026 — KOTA BAUBAU`.

## Rendering
- Prefer Eevee for efficient rendering.
- 1920×1080.
- 30 fps.
- Keep materials and effects efficient enough for an RTX 4050 6 GB / 16 GB RAM class machine.

## Project hygiene
- Organize objects into clearly named collections.
- Keep the scene editable.
- Save checkpoints before destructive operations.
- Do not overwrite source geodata.
- Store previews/final renders in `renders/`.
- Save final scene as `EC2026_Region_Final.blend`.

## Autonomous workflow
1. Inspect available project files first.
2. Validate expected geodata/assets and report missing inputs succinctly.
3. Build a lightweight base scene first.
4. Render a low-cost preview.
5. Inspect the preview for clipping, broken geometry, scale, lighting, and performance problems.
6. Fix obvious problems without asking unless a missing input blocks progress.
7. Create the final animation setup.
8. Render final output and save the Blender scene.
