import csv
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from area_schedule import displayed, main, read_rooms, summarize, to_square_metres


class AreaScheduleTests(unittest.TestCase):
    def test_unit_conversion(self):
        self.assertEqual(to_square_metres("1000000", "mm2"), Decimal("1"))
        self.assertEqual(to_square_metres("10000", "cm2"), Decimal("1"))
        self.assertEqual(to_square_metres("100", "ft2"), Decimal("9.290304"))
        self.assertEqual(to_square_metres("144", "in2"), Decimal("0.09290304"))

    def test_invalid_values(self):
        for value, unit in [("-1", "m2"), ("NaN", "m2"), ("Infinity", "m2"),
                            ("ABC", "m2"), ("10", "unknown")]:
            with self.subTest(value=value, unit=unit):
                with self.assertRaises(ValueError):
                    to_square_metres(value, unit)

    def test_grouping_across_levels(self):
        rows = summarize([
            ("01", "GF", "Retail", Decimal("10.2")),
            ("02", "GF", "Service", Decimal("3")),
            ("03", "L1", "Retail", Decimal("5")),
        ])
        self.assertIn(("level", "GF", "", 2, Decimal("13.2")), rows)
        self.assertIn(("zone", "", "Retail", 2, Decimal("15.2")), rows)
        self.assertEqual(rows[-1], ("total", "", "", 3, Decimal("18.2")))

    def test_rounding_after_summing(self):
        rows = summarize([
            ("01", "GF", "Retail", Decimal("1.004")),
            ("02", "GF", "Retail", Decimal("1.004")),
        ])
        self.assertEqual(displayed(rows[-1][-1]), "2.01")

    def test_empty(self):
        self.assertEqual(summarize([]), [("total", "", "", 0, Decimal("0"))])

    def test_csv_end_to_end(self):
        with tempfile.TemporaryDirectory() as directory:
            src = Path(directory) / "rooms.csv"
            dest = Path(directory) / "summary.csv"
            src.write_text("room,level,zone,area,unit\nA,GF,Office,1000000,mm2\nB,GF,Office,2,m2\n",
                           encoding="utf-8")
            self.assertEqual(main([str(src), str(dest)]), 0)
            with dest.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[-1]["area_m2"], "3.00")
            self.assertEqual(rows[-1]["room_count"], "2")

    def test_invalid_csv_location(self):
        with tempfile.TemporaryDirectory() as directory:
            src = Path(directory) / "rooms.csv"
            src.write_text("room,level,zone,area,unit\nA,GF,Office,-3,m2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "line 2"):
                read_rooms(src)


if __name__ == "__main__":
    unittest.main()
