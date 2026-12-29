"""Generate the website, structured metadata, CSV and SVG. Use render.cjs for the PNG."""
from analysis import analyse, ROOT, OUT, YEARS
from figure import make
from html import escape
import json

def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</','<\\/')

def main():
    cells, table = analyse()
    s = json.loads((ROOT/'story.json').read_text())
    url = 'https://taza.ae/research/satellite/' + s['id'] + '/'
    make(cells,s['title'],s['alt'])
    template=(ROOT/'page.html').read_text()
    schema = {'@context':'https://schema.org','@type':'Dataset','name':s['title'],
              'url':url, 'description':s['dek'], 'image':url+'main.png',
              'creator':{'@type':'Organization','name':'Taza Research','url':'https://taza.ae/research/'},
              'temporalCoverage':'2022/2024','spatialCoverage':{'@type':'Place','name':'Dubai, United Arab Emirates, excluding Hatta'},
              'isBasedOn':[a['url'] for a in s['sources'][:2]],
              'license':'https://creativecommons.org/licenses/by/4.0/',
              'distribution':[{'@type':'DataDownload','name':name,'encodingFormat':'text/csv','contentUrl':url+file}
                         for name,file in [('Rank thresholds and sensitivity tests','data.csv'),('Square values and ranks','cells.csv')]]}
    data = [[int(i[1:4]),int(i[5:]),int(r['region_ha']*100),int(r['land_share']*100),
            *[int(r['green_ha_'+y]*100) for y in YEARS],*[int(r['radiance_'+y]*10) for y in YEARS]]
            for i,r in cells.items()]
    sections=''.join('<h2>'+escape(t['title'])+'</h2>'+''.join('<p>'+escape(p)+'</p>'for p in t['paragraphs'])for t in s['sections'])
    script=(ROOT/'map.js').read_text().replace('@@cells@@',compact(data))
    rows=''
    for mode in (*YEARS,'median'):
        r=next(a for a in table if a['scenario']==mode and a['max_rank']==100)
        rows+='<tr><th scope="row">'+('Median' if mode=='median' else mode)+'</th>'+''.join('<td>'+str(r[k])+'</td>'for k in ['green_cells','bright_cells','common_cells'])+'</tr>'
    subs=dict(schema=compact(schema), url=url, script=script, mast=(ROOT/'art/mast.svg').read_text(), sections=sections,yearrows=rows,
        sources=''.join('<li><a href="'+escape(d['url'])+'">'+escape(d['name'])+'</a></li>' for d in s['sources']))
    for k,v in s.items():
        if isinstance(v,str):subs[k]=escape(v)
    for key,html in subs.items():template=template.replace('@@'+key+'@@',html)
    assert '@@' not in template
    (OUT/'index.html').write_text(template)
    (OUT/'story.json').write_bytes((ROOT/'story.json').read_bytes())

if __name__ == '__main__':
    main()
