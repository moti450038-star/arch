"""Rhino 8 Python 3: export selected closed planar room curves to CSV."""
import csv
import math
import Rhino
import rhinoscriptsyntax as rs
import scriptcontext as sc


def run():
    ids = rs.GetObjects(
        "Select closed planar room boundaries (one curve per room)",
        rs.filter.curve, preselect=True
    )
    if not ids:
        return
    path = rs.SaveFileName("Save room area schedule", "CSV files (*.csv)|*.csv||")
    if not path:
        return
    if str(sc.doc.ModelUnitSystem) in ("None", "CustomUnits", "Unset"):
        print("Set the model to a supported real-world unit system before exporting.")
        return
    factor = Rhino.RhinoMath.UnitScale(sc.doc.ModelUnitSystem, Rhino.UnitSystem.Meters)
    if not math.isfinite(factor) or factor <= 0:
        print("Cannot determine a valid model-to-metre conversion.")
        return
    rows = []
    skipped = []
    for object_id in ids:
        curve = rs.coercecurve(object_id)
        if curve is None or not curve.IsValid or not curve.IsClosed or not curve.IsPlanar(sc.doc.ModelAbsoluteTolerance):
            skipped.append(str(object_id))
            continue
        # Curves crossing themselves are ambiguous room boundaries.
        intersections = Rhino.Geometry.Intersect.Intersection.CurveSelf(curve, sc.doc.ModelAbsoluteTolerance)
        if intersections is not None and intersections.Count:
            skipped.append(str(object_id))
            continue
        props = Rhino.Geometry.AreaMassProperties.Compute(curve)
        if props is None:
            skipped.append(str(object_id))
            continue
        try:
            area = props.Area * factor * factor
        finally:
            props.Dispose()
        if not math.isfinite(area) or area <= 0:
            skipped.append(str(object_id))
            continue
        rows.append([
            rs.GetUserText(object_id, "room") or rs.ObjectName(object_id) or str(object_id),
            rs.GetUserText(object_id, "level") or "Unassigned",
            rs.GetUserText(object_id, "zone") or rs.ObjectLayer(object_id) or "Unassigned",
            str(area), "m2"
        ])
    if rows:
        with open(path, "w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["room", "level", "zone", "area", "unit"])
            writer.writerows(rows)
        print("Exported {} room boundaries to {}".format(len(rows), path))
    else:
        print("No eligible room boundaries; no file was written.")
    if skipped:
        print("Skipped {} invalid or ambiguous curves:".format(len(skipped)))
        for object_id in skipped:
            print(object_id)


if __name__ == "__main__":
    run()
