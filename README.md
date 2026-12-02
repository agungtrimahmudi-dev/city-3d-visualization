# City 3D Visualization

A working scaffold for turning public geodata of a city into a styled 3D scene
rendered in Blender. The repository holds the project structure, a one-command
public data fetcher, a validator, and the run order for the agent that does the
modelling.

This is a reference implementation. The target region is a placeholder
(`DEFAULT_REGION_CODE = "0000"`), and no administrative data, boundary files or
renders from a real region are included.

## The problem

A 3D city model is not one task, it is five that fail differently:

- Boundary, district, road, building and water data each live in a different
  public service with a different schema, licence and rate limit.
- Building footprints from OpenStreetMap arrive with inconsistent heights,
  so a naive import produces a city of flat boxes.
- Coordinate reference systems disagree between sources, and the error only
  shows up after the render, when nothing lines up.
- Assets go missing silently. A render starts, runs for forty minutes, and fails
  on a missing coastline file.

The scaffold exists to make those failures happen early and loudly, at file level,
before Blender is ever opened.

## What this does

One command fetches the geodata:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\fetch_all_data.ps1
```

or directly:

```sh
python scripts/fetch_region_data.py
```

It pulls boundary and district polygons from the national geospatial service,
then buildings, roads, waterways and public business points from OpenStreetMap via
Overpass. Every response is cached raw under `data/_raw_cache/` so a failed parse
does not mean a second network round trip.

`scripts/validate_project.py` then checks the expected file layout and reports
what is present and missing, writing `docs/validation_report.json`.

## Design decisions

Everything region-specific is a constant, not a hardcoded literal.
  `DEFAULT_REGION_CODE` and `REGION_NAME` at the top of the fetcher are the only
  places the target region appears. The administrative field name used by the
  upstream service (`KDBBPS`, an Indonesian geospatial code field) is kept as-is
  because renaming it would silently break the query.

Cache first, parse second.
  Raw responses are written before any transformation. When a schema surprise
  shows up, the fix can be tested against the cache instead of re-fetching.

Validation is a separate, cheap step.
  A missing file is reported in milliseconds rather than discovered after a
  render burns an hour.

Attribution is carried into the output.
  `data/SOURCE_MANIFEST.json` records which provider produced each layer and
  which licence applies, so the provenance travels with the derived files.

## Layout

```
data/          geojson layers + raw cache + source manifest
assets/        visual assets (logos, textures)
refs/          visual references for styling
renders/       preview and final output
scripts/       fetcher, validator, runbook
docs/          project overview, QGIS checklist, run order, agent prompts
```

## Run order

1. `docs/01_PROJECT_OVERVIEW.md`
2. `docs/02_QGIS_PREP_CHECKLIST.md` — prepare and reproject the geodata
3. `docs/06_FOLDER_FILL_ORDER.md`
4. `python scripts/validate_project.py`
5. `docs/BLENDER_PRECHECK.md`
6. `docs/MASTER_PROMPT_ASTRA.md` — the modelling and styling brief

## Known limitations

- The fetcher depends on public endpoints with no SLA; Overpass in particular
  rate-limits aggressively and the script relies on its cache to stay polite.
- Building heights are often absent in OpenStreetMap, so the visual result is
  plausible rather than accurate. This is documented in the prompts rather than
  hidden behind fake `height` values.
- The validator checks file presence and basic structure, not geographic
  correctness. Misaligned layers still pass validation and only show up visually.
- Business points are shown as public POIs only, and are explicitly not a count
  of registered businesses.

## License

MIT, see [LICENSE](LICENSE).
