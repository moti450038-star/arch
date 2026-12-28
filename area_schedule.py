"""Generate an architectural area report from a CSV of measured room areas."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

SQM_PER_UNIT = {
    "mm2": Decimal("0.000001"),
    "cm2": Decimal("0.0001"),
    "m2": Decimal("1"),
    "ft2": Decimal("0.09290304"),
    "in2": Decimal("0.00064516"),
}
REQUIRED = {"room", "level", "zone", "area", "unit"}


def decimal_value(value, label):
    try:
        number = Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError(f"{label} must be a number") from None
    if not number.is_finite() or number < 0:
        raise ValueError(f"{label} must be finite and nonnegative")
    return number


def to_square_metres(value, unit):
    unit = unit.strip().lower()
    if unit not in SQM_PER_UNIT:
        raise ValueError(f"unsupported area unit: {unit!r}")
    return decimal_value(str(value), "area") * SQM_PER_UNIT[unit]


def read_rooms(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError("missing columns: " + ", ".join(sorted(missing)))
        rows = []
        for number, row in enumerate(reader, 2):
            try:
                room = (row["room"] or "").strip()
                level = (row["level"] or "").strip()
                zone = (row["zone"] or "").strip()
                if not all((room, level, zone)):
                    raise ValueError("room, level and zone must not be blank")
                area = to_square_metres(row["area"] or "", row["unit"] or "")
            except ValueError as exc:
                raise ValueError(f"line {number}: {exc}") from None
            rows.append((room, level, zone, area))
    return rows


def summarize(rooms):
    groups = defaultdict(lambda: [0, Decimal("0")])
    for _, level, zone, area in rooms:
        for key in (("level_zone", level, zone), ("level", level, ""), ("zone", "", zone), ("total", "", "")):
            groups[key][0] += 1
            groups[key][1] += area
    groups.setdefault(("total", "", ""), [0, Decimal("0")])
    order = {"level_zone": 0, "level": 1, "zone": 2, "total": 3}
    return [(scope, level, zone, *groups[(scope, level, zone)])
            for scope, level, zone in sorted(groups, key=lambda k: (order[k[0]], k[1], k[2]))]


def displayed(area):
    return format(area.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")


def write_report(rows, path):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["scope", "level", "zone", "room_count", "area_m2"])
        for scope, level, zone, count, area in rows:
            writer.writerow([scope, level, zone, count, displayed(area)])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV with room,level,zone,area,unit columns")
    parser.add_argument("output", type=Path, help="destination CSV for totals")
    args = parser.parse_args(argv)
    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError("input and output must be different files")
        rooms = read_rooms(args.input)
        result = summarize(rooms)
        write_report(result, args.output)
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(f"{len(rooms)} rooms; {displayed(result[-1][-1])} m² total")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
