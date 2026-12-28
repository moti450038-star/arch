"""Rhino 8 Python 3: export read-only layer inventory to CSV."""
import csv
import rhinoscriptsyntax as rs


def run():
    layers = rs.LayerNames()
    if not layers:
        print("No layers found.")
        return
    path = rs.SaveFileName("Save layer audit", "CSV files (*.csv)|*.csv||")
    if not path:
        return
    rows = []
    for layer in sorted(layers, key=str.lower):
        ids = rs.ObjectsByLayer(layer) or []
        rows.append([
            layer, len(ids),
            "yes" if rs.IsLayerVisible(layer) else "no",
            "yes" if rs.IsLayerLocked(layer) else "no",
            "review" if not ids else ""
        ])
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["layer", "object_count", "visible", "locked", "review"])
        writer.writerows(rows)
    print("Audited {} layers. {} have no directly reported objects.".format(
        len(rows), sum(row[1] == 0 for row in rows)))
    print("No objects or layers were modified.")


if __name__ == "__main__":
    run()
