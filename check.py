"""Independent offline verification with integer units, exact fractions and binary search."""
from pathlib import Path
from decimal import Decimal
from fractions import Fraction
from bisect import bisect_right
from xml.etree import ElementTree as ET
import csv, hashlib, json, re, struct
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'public'

def read(path):
    with (ROOT/path).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def keyed(path,n):
    rows=read(path)
    by={r['cell']:r for r in rows}
    assert len(rows)==len(by)==n
    return by

def units(v,scale):
    exact=Decimal(v)*scale
    assert int(exact)==exact and exact>=0
    return int(exact)

for line in (ROOT/'INPUTS.sha256').read_text().splitlines():
    h,p=line.split('  ')
    assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h

a=keyed('src/land/cells.csv',5226)
b=keyed('src/night/cells.csv',5226)
g=keyed('src/land/green_ha_by_year.csv',5226)
v=keyed('src/night/viirs_radiance_by_year.csv',5226)
assert a.keys()==b.keys()==g.keys()==v.keys()
eligible=set()
ha,light,cover={},{},{}
for key,c in a.items():
    assert re.fullmatch(r'E\d{3}N\d{4}',key)
    assert all(Decimal(c[q])==Decimal(b[key][q]) for q in ('lat','lon','region_ha'))
    cover[key]=units(c['region_ha'],100)
    if cover[key]>=9500 and units(b[key]['land_share'],100)>=90:
        eligible.add(key)
    ha[key]=[units(g[key][str(y)],100)for y in range(2022,2025)]
    light[key]=[units(v[key][str(y)],10)for y in range(2022,2025)]
assert len(eligible)==3709
cells=keyed('public/cells.csv',3709)
assert set(cells)==eligible
for key,c in cells.items():
    assert all(Decimal(c[q])==Decimal(b[key][q]) for q in ('lat','lon','region_ha','land_share'))
    for series,column,factor in ((ha,'green_ha',100),(light,'radiance',10)):
        assert units(c[column],factor)==sorted(series[key])[1]
        assert [units(c[column+'_'+str(y)],factor)for y in range(2022,2025)]==series[key]
# Reconstruct the two earlier 2024 Atlas comparisons from the original inputs.
def half(d):
    left=sum(d.values())
    for val in sorted(d.values(),reverse=True):
        left-=2*val
        if left<=0:return {i for i in d if d[i]>=val}
for domain,expected in [(set(a),(236,416,42)),(eligible,(223,385,38))]:
    gha=half({k:ha[k][-1] for k in domain})
    rad=half({k:light[k][-1]*cover[k] for k in domain})
    assert (len(gha),len(rad),len(gha&rad))==expected
print('2024 Atlas at 50% of each total', 'PASS')
rows=read('public/data.csv')
params={(r['scenario'],int(r['max_rank'])):r for r in rows}
assert len(params)==len(rows)==1414
modes=('median','2022','2023','2024','mean','share','all_land')
for mode in modes:
    domain=eligible if mode!='all_land' else {i for i in eligible if Decimal(b[i]['land_share'])==1}
    def measure(values,i):
        if mode.isnumeric():return values[i][int(mode)-2022]
        if mode=='mean':return Fraction(sum(values[i]),3)
        med=sorted(values[i])[1]
        if mode=='share' and values is ha:return Fraction(med*10000,cover[i])
        return med
    tables=[]
    for values,rankcol in [(ha,'green_rank_'),(light,'light_rank_')]:
        measured={k:measure(values,k)for k in domain}
        ordered=sorted(measured.values())
        for k in eligible:
            actual=cells[k][rankcol+mode]
            if k in domain:
                expected=len(ordered)-bisect_right(ordered,measured[k])+1
                assert int(actual)==expected
            else:assert actual==''
        tables.append((measured,ordered))
    for n in [*range(1,201),371,742]:
        row=params[mode,n]
        (green,gs),(viirs,vs)=tables
        left={k for k in domain if green[k]>=gs[-n]}
        right={k for k in domain if viirs[k]>=vs[-n]}
        assert [int(row[x]) for x in ('eligible_cells','green_cells','bright_cells','common_cells','green_only','bright_only')]==[len(domain),len(left),len(right),len(left&right),len(left-right),len(right-left)]
        assert abs(float(row['green_floor'])-float(gs[-n])/100)<5.1e-9
        assert abs(float(row['radiance_floor_nw_cm2_sr'])-float(vs[-n])/10)<5.1e-9
        assert row['green_unit']==('percent' if mode=='share' else 'ha')
        if n==100 and mode in ['median','share','mean']:
            assert left&right=={'E328N2791','E314N2776'}
            if mode=='median':
                points=lambda p:(int(p[1:4]),int(p[5:]))
                near=sum(any(max(abs(i-j)for i,j in zip(points(k),points(m)))<=1 for m in right)for k in left)
                assert near==12
        if n==101 and mode=='median':
            assert left&right=={'E328N2791','E314N2776','E327N2789','E329N2791'}
            assert (len(left),len(right))==(102,101)
            assert green['E329N2791']==4275 and viirs['E327N2789']==1207
            assert gs[-100]==4293 and vs[-100]==1208
print('Verified all source joins, published readings, ranks and 1,414 scenarios')
for n,target in [(25,0),(32,0),(33,1),(100,2),(101,4),(371,85)]:
    assert int(params['median',n]['common_cells'])==target
assert [int(params[m,100]['common_cells'])for m in modes]==[2,4,3,3,2,2,4]
assert params['all_land',100]['eligible_cells']=='3687'
page=(OUT/'index.html').read_text()
assert page.count('<style>')==page.count('User-Agent header.')==1
assert 'https://creativecommons.org/licenses/by/4.0/'in page
assert '@@'not in page and str(ROOT)not in page
for path in ['data.csv','cells.csv','main.svg','main.png']:assert 'href="'+path+'"' in page
assert '<link rel="canonical" href="https://taza.ae/research/satellite/green-and-bright/">'in page
s=json.loads((OUT/'story.json').read_text())
assert s['title'] in page and s['id']=='green-and-bright'
if (OUT/'main.png').exists():
    assert struct.unpack('>II',(OUT/'main.png').read_bytes()[16:24])==(2400,2030)
assert ET.parse(OUT/'main.svg').getroot().get('viewBox')=='0 0 1200 1015'
print('Checked web metadata, image and news feed compatibility')
