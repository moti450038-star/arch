# Architectural Automation Toolkit

Open-source Python utilities for architectural production. The toolkit targets common tasks in small design practices: producing room area schedules, converting area units consistently, and reviewing CAD model layers before delivery.

## Tools

| Script | Purpose | Environment |
| --- | --- | --- |
| `rhino_area_export.py` | Export areas of selected closed planar room boundaries to CSV | Rhino 8 (Python 3) |
| `rhino_layer_audit.py` | Export a layer inventory and flag layers for review | Rhino 8 (Python 3) |
| `area_schedule.py` | Aggregate room areas by level and program zone | Python 3.9+ |

### 1. Export room areas in Rhino

1. Open a copy of your model in Rhino 8 and set its model units correctly.
2. Prepare one valid, closed planar boundary per room. Use **SetUserText** to optionally assign `room`, `level`, and `zone` values to each boundary.
3. Open Rhino's Python 3 Script Editor (the `ScriptEditor` command), open `rhino_area_export.py`, and run it.
4. Select the room curves and choose a CSV destination.
5. Review the command history for any skipped curves.

The script uses Rhino's geometry APIs and converts areas to square metres using the document unit scale. Each curve is measured independently; holes, overlapping areas, duplicate selections, and regulatory gross/net area definitions require manual review. Plan boundaries must be drawn in the intended measuring plane. The file does not alter the model.

### 2. Generate an area schedule

No third-party packages are needed. Run in a terminal from the repository folder:

```sh
python area_schedule.py example_rooms.csv area_report.csv
```

The input CSV has five required columns:

```csv
room,level,zone,area,unit
Reception,GF,Public,45,m2
Office,L1,Workspaces,28000000,mm2
```

Accepted area units are `mm2`, `cm2`, `m2`, `ft2`, and `in2`. The output gives room counts and totals by level and zone, both individually and combined, and a grand total. All area values are converted to square metres and rounded to two decimal places **after** aggregation. Check that source room records are unique and that the measured area definition matches your project's requirements. AutoCAD or spreadsheet exports can also be used after being mapped to the same CSV columns.

### 3. Audit layers in Rhino

Open and run `rhino_layer_audit.py` from the Rhino 8 Python 3 Script Editor, then choose a destination. The report includes each layer's name, directly reported object count, visibility and locked status. Layers with no directly reported objects are flagged for review. No objects or layers are deleted. Before any manual cleanup, check nested layers, block definitions, references, and project standards.

## Development

```sh
python -m unittest -v
```

The standalone scheduling utility has automated tests for unit conversion, grouping, rounding, invalid input and CSV output. Rhino scripts require Rhino 8 for integration testing. Test them on a copy before use in live projects.

## Project status

This is an initial public-release candidate. The supplied example data are synthetic. Adoption, download counts, and dependent projects have not yet been measured.

Potential future contributions include DXF data import, model checks, mapping of office layer standards, and richer CSV/Excel reports. Bug reports and pull requests are welcome, especially with small anonymized test examples.

## License

MIT. See [LICENSE](LICENSE).
