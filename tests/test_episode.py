"""Make the published examples traceable to the precise trial and units."""
import csv
from pathlib import Path
import unittest

from edge_cases import pump_reference
from explorer import render
from gearing import G


def read(table, **filters):
    with Path('results', table + '.csv').open(encoding='utf8', newline='') as f:
        return [r for r in csv.DictReader(f) if all(r[k] == v for k, v in filters.items())]


class Episode(unittest.TestCase):
    def test_same_volume_different_assumptions(self):
        cases = read('job_replay', city='Lulea', drive='gear')
        for p, size, eta, full in [('8', '250.0', '0.5', 37), ('8', '250.0', '0.4', 17),
                                   ('16', '300.0', '0.4', 37)]:
            row, = [r for r in cases if (r['MPa'], r['capacity_J'], r['efficiency']) == (p, size, eta)]
            self.assertEqual(int(row['full']), full)
            if full == 37:
                self.assertAlmostEqual(float(row['litres']), 370.)
                wh = float(row['litres']) * G / (.4 * 3600)
                self.assertAlmostEqual(wh, pump_reference()['pump_Wh'])
                self.assertAlmostEqual(wh / 10, .252, places=3)

    def test_store_comparisons(self):
        base = read('accumulator', site='Lulea', layout='mixed', cells='24', trial='scale')
        for kind, pitch, work in [('ratchet', '1.0', 174.3), ('oil', '', 219.6)]:
            row, = [r for r in base if (r['kind'], r['pitch_mm']) == (kind, pitch)]
            self.assertAlmostEqual(float(row['shaft_Wh']), work, places=1)
        jobs = read('accumulator_duty', site='Lulea', litres_per_thaw='100')
        met = {(r['kind'], r['pitch_mm'], r['leak_ml_h']): int(r['met']) for r in jobs}
        self.assertEqual(met['ratchet', '1.0', '0.0'], 33)
        self.assertEqual(met['ratchet', '0.1', '0.0'], 34)
        self.assertEqual(met['oil', '', '0.0'], 34)
        self.assertEqual(met['oil', '', '0.1'], 31)

    def test_explorer_is_current(self):
        self.assertEqual(Path('explorer.html').read_text(encoding='utf8'), render())

    def test_offline_experiments(self):
        for name in ('ratchet', 'gearbox', 'explorer'):
            text = Path(name + '.html').read_text(encoding='utf8')
            self.assertNotRegex(text, r'(?i)<(?:script|iframe|img)\b[^>]*\bsrc\s*=|fetch\(|@import\s')
            self.assertNotIn('base64,', text)
