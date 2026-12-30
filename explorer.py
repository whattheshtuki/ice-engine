"""Build a self-contained explorer from the numerical results. No server needed."""
import csv
import json
from pathlib import Path


def rows(stem):
    with Path('results', stem + '.csv').open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def render():
    fields = ('annual_Wh mean_mW gross_Wh converted_Wh reset_Wh idle_Wh pump_Wh '
              'equiv_strokes peak_mech_W cost_index_USD wear_index max_MPa max_ice').split()
    grid = [[round(float(r[k]), 6) for k in fields] for r in rows('grid')]
    assert len(grid) == 11520
    shroud = [[float(r[k]) for r in rows('solar_check')] for k in ('fixed_Wh', 'selective_Wh', 'moves')]
    charge = [float(r['pushed_J']) for r in rows('charge')]
    html = Path('tools/explorer.html').read_text(encoding='utf8')
    for name, value in [('RESULTS', grid), ('SHROUD', shroud), ('CHARGE', charge)]:
        token = '/*' + name + '*/'
        assert html.count(token) == 1
        html = html.replace(token, json.dumps(value, allow_nan=False, separators=(',', ':')))
    return html


if __name__ == '__main__':
    Path('explorer.html').write_text(render(), encoding='utf8', newline='\n')
