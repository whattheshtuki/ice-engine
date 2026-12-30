"""Recheck the archived numeric ledgers and local explorer against their inputs."""
import csv
import json
import math
import re
from pathlib import Path
from urllib.parse import unquote
import unittest

from engine import KINDS
from study import GRID, SCENARIOS, WEATHER


def rows(stem):
    with Path("results", stem + ".csv").open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


class OutputTests(unittest.TestCase):
    def test_grid_rows(self):
        grid = rows("grid")
        self.assertEqual(len(grid), len(SCENARIOS) * len(GRID))
        for i, row in enumerate(grid):
            site, j = divmod(i, len(GRID))
            self.assertEqual(row["scenario"], SCENARIOS[site])
            d = {k: float(x) for k, x in row.items() if k not in ("scenario", "drive")}
            self.assertTrue(all(math.isfinite(x) for x in d.values()))
            self.assertEqual((KINDS.index(row["drive"]), d["MPa"], d["mm"],
                              d["target"], d["fins"]), GRID[j])
            self.assertLessEqual(d["max_MPa"], d["MPa"] + 1e-8)
            self.assertLessEqual(d["max_ice"], d["target"] + 1e-8)
            self.assertGreaterEqual(d["entropy_JK"], -1e-7)
            self.assertLess(abs(d["residual_J"]), .001)
            self.assertGreaterEqual(d["gross_Wh"], d["converted_Wh"] - 1e-9)
            self.assertAlmostEqual(d["annual_Wh"], d["converted_Wh"] - d["reset_Wh"]
                                   - d["idle_Wh"] - d["pump_Wh"], places=8)
            hours = 8764.8 if row["scenario"] in WEATHER else 8760
            self.assertAlmostEqual(d["annual_Wh"], d["mean_mW"] * hours / 1000, places=8)

    def test_shroud_costs(self):
        for row in rows("solar_check"):
            d = {k: float(v) for k, v in row.items()}
            benefit = d["selective_Wh"] - d["fixed_Wh"]
            for key, watts, joules in [("low_gain_Wh", 5e-6, .2), ("costly_gain_Wh", 50e-6, 1)]:
                self.assertAlmostEqual(d[key], benefit - watts * 8764.8 - joules * d["moves"] / 3600)

    def test_embedded_results(self):
        page = Path("explorer.html").read_text(encoding="utf8")
        self.assertNotRegex(page, r"@[a-z]+@|/\*(?:RESULTS|SHROUD|CHARGE)\*/")
        self.assertNotIn("base64,", page)
        self.assertNotIn('@field-',page)

        def extract(name):
            return json.loads(page.split("const " + name + "=", 1)[1].split(";", 1)[0])

        fields = ("annual_Wh mean_mW gross_Wh converted_Wh reset_Wh idle_Wh pump_Wh "
                  "equiv_strokes peak_mech_W cost_index_USD wear_index max_MPa max_ice").split()
        self.assertEqual(extract("grid"), [[round(float(row[k]), 6) for k in fields]
                                          for row in rows("grid")])
        self.assertEqual(extract("inputs"), [float(r["pushed_J"]) for r in rows("charge")])
        self.assertEqual(extract("[fixed,active,moves]"),
                         [[float(r[k]) for r in rows("solar_check")]
                          for k in ["fixed_Wh", "selective_Wh", "moves"]])

    def test_reader_links(self):
        for pattern in ["*.md", "docs/*.md", "data/*.md"]:
            for path in Path(".").glob(pattern):
                for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf8")):
                    if not link.startswith(("https://", "http://", "#")):
                        self.assertTrue((path.parent / unquote(link.split("#")[0])).exists(), (path, link))
