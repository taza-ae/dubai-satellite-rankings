"""Rebuild the two rankings. Requires only the Python standard library."""
from pathlib import Path
from decimal import Decimal as D
from statistics import median
from collections import defaultdict
import csv
import hashlib

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'public'
YEARS = ('2022', '2023', '2024')
SCENARIOS = ('median', *YEARS, 'mean', 'share', 'all_land')
LIMITS = (*range(1, 201), 371, 742)

def rows(path):
    with (ROOT / 'src' / path).open(newline='', encoding='utf-8') as f:
        data = list(csv.DictReader(f))
    by_id = {r['cell']: r for r in data}
    assert len(data) == len(by_id) == 5226
    return by_id

def read():
    for line in (ROOT / 'INPUTS.sha256').read_text().splitlines():
        h, path = line.split('  ', 1)
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != h:
            raise ValueError('Source mismatch in ' + path)
    cells, land, veg, light = map(rows, (
        'night/cells.csv', 'land/cells.csv', 'land/green_ha_by_year.csv',
        'night/viirs_radiance_by_year.csv'))
    assert cells.keys() == land.keys() == veg.keys() == light.keys()
    out = {}
    for key in sorted(cells):
        c = cells[key]
        assert all(D(c[k]) == D(land[key][k]) for k in ('lon', 'lat', 'region_ha'))
        if D(c['region_ha']) < 95 or D(c['land_share']) < D('0.90'):
            continue
        row = {k: D(c[k]) for k in ('lon', 'lat', 'region_ha', 'land_share')}
        for k, table in [('green_ha', veg), ('radiance', light)]:
            for y in YEARS:
                row[k+'_'+y] = D(table[key][y])
            row[k] = median(row[k+'_'+y] for y in YEARS)
        out[key] = row
    assert len(out) == 3709
    return out

def values(row, column, scenario):
    if scenario in YEARS:
        return row[column+'_'+scenario]
    if scenario == 'mean':
        return sum(row[column+'_'+y] for y in YEARS) / 3
    if scenario == 'share' and column == 'green_ha':
        return row['green_ha'] / row['region_ha'] * 100
    return row[column]

def rank(cells, column, scenario):
    """Competition ranking by exact source readings. Every tie receives the first position."""
    groups = defaultdict(list)
    for i, row in cells.items():
        if scenario == 'all_land' and row['land_share'] < 1:
            continue
        groups[values(row, column, scenario)].append(i)
    r = {}
    for value in sorted(groups, reverse=True):
        pos = len(r) + 1
        r.update({i: pos for i in groups[value]})
    return r

def num(value):
    return format(round(value, 8), 'f').rstrip('0').rstrip('.') or '0'

def write(name, records):
    with (OUT / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(records[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(records)

def analyse():
    OUT.mkdir(exist_ok=True)
    cells = read()
    tables = []
    for scenario in SCENARIOS:
        green = rank(cells, 'green_ha', scenario)
        bright = rank(cells, 'radiance', scenario)
        assert green.keys() == bright.keys()
        for i, row in cells.items():
            row['green_rank_'+scenario] = green.get(i, '')
            row['light_rank_'+scenario] = bright.get(i, '')
        for n in LIMITS:
            g = {i for i, r in green.items() if r <= n}
            b = {i for i, r in bright.items() if r <= n}
            tables.append(dict(
                scenario=scenario, max_rank=n, eligible_cells=len(green),
                green_cells=len(g), bright_cells=len(b), common_cells=len(g & b),
                green_only=len(g - b), bright_only=len(b - g),
                green_floor=num(min(values(cells[i], 'green_ha', scenario) for i in g)),
                green_unit='percent' if scenario == 'share' else 'ha',
                radiance_floor_nw_cm2_sr=num(min(values(cells[i], 'radiance', scenario) for i in b))))
    write('data.csv', tables)
    write('cells.csv', [dict(cell=i, **row) for i, row in cells.items()])
    return cells, tables

if __name__ == '__main__':
    analyse()
