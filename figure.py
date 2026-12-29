"""Draw a vector news graphic from the same cells used by the interactive map."""
from html import escape
from analysis import ROOT, OUT

ink, teal, orange, rust = '#0E2A33', '#00776F', '#E86832', '#AF3915'
muted, pale, line = '#45626C', '#EEF5F3', '#C9D9D7'
blue = '#3747A4'
both = ['E328N2791','E314N2776']
new = ['E327N2789','E329N2791']

def make(cells, title, alt):
    a = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1015" viewBox="0 0 1200 1015" role="img" aria-labelledby="title description" font-family="Helvetica Neue,Arial,sans-serif">',
         f'<title id="title">{escape(title)}</title><desc id="description">{escape(alt)}</desc>',
         '<rect width="1200" height="1015" fill="white"/>', (ROOT/'art/mast.svg').read_text()]
    add = a.append
    def t(x,y,text,size=20,w=500,c=ink,anchor='start',ls=0):
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{anchor}" letter-spacing="{ls}">{escape(str(text))}</text>')
    def box(x,y,w,h,color,rx=0):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{rx}"/>')
    def dot(x,y,r,c):
        add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
    def pos(i):
        return 61+(int(i[1:4])-288)*7, 257+(2803-int(i[5:]))*7
    t(48,151,'One extra rank doubles the overlap in Dubai',49,720,ls=-1.45)
    t(50,192,'Ranking the same 3,709 squares by vegetation and light at night · 1 km² each',27,480,muted)
    box(46,223,611,611,'#F0F6F5',16)
    for i, c in cells.items():
        x,y=pos(i)
        veg = c['green_rank_median'] <= 100
        lit = c['light_rank_median'] <= 100
        if veg:
            box(x-3.25,y-3.25,6.5,6.5,teal,.6)
        elif lit:
            dot(x,y,3.4,orange)
        else:
            box(x-3,y-3,6,6,'#D4E2E1',.7)
    t(84,266,'N',17,700,muted,'middle')
    add('<path d="M84 274L76 296L84 292L92 296Z" fill="#45626C"/>')
    t(112,355,'Arabian Gulf',20,550,muted)
    box(74,794,70,3,ink)
    for x in [74,144]:
        box(x,788,2,9,ink)
    t(109,781,'10 km',17,630,muted,'middle')
    for name,i in zip(['A','B'],both):
        x,y = pos(i)
        add(f'<path d="M{x-60} {y-34}L{x} {y}" fill="none" stroke="white" stroke-width="5"/>')
        add(f'<path d="M{x-60} {y-34}L{x} {y}" fill="none" stroke="{ink}" stroke-width="2"/>')
        dot(x-62,y-35,16,blue)
        t(x-62,y-28,name,20,700,'white','middle')
        dot(x,y,9,'white')
        dot(x,y,6,blue)
    t(696,259,'RANK 100',18,700,muted,ls=1.3)
    t(696,309,'2 squares in both',42,740,ink,ls=-1)
    for j,(n,label,c) in enumerate([(98,'Most vegetation only',teal),(98,'Brightest at night only',rust),(2,'Both lists',blue)]):
        y=353+36*j
        if j==0:box(698,y-15,15,15,c,1.5)
        elif j==1:dot(705,y-8,8,orange)
        else:dot(705,y-8,8,blue)
        t(731,y,label,23,500)
        t(1144,y,n,25,720,c,'end')
    box(693,450,462,1,line)
    t(696,486,'RANKS IN EACH LIST',17,700,muted,ls=.9)
    t(1015,486,'Green',19,650,teal,'end')
    t(1144,486,'Night',19,650,rust,'end')
    for j,i in enumerate(both+new):
        y=526+40*j
        if j>=2:y+=112
        if j==2:
            box(686,596,473,238,pale,15)
            t(706,633,'RANK 101',17,700,muted,ls=1.2)
            t(706,677,'2 more join both lists',34,720,ink,ls=-.7)
        if j<2:
            dot(707,y-8,13,blue)
            t(707,y-2,'AB'[j],16,740,'white','middle')
        else:
            t(708,y,'+',26,650,ink,'middle')
        t(732,y,i,21,560)
        t(1015,y,cells[i]['green_rank_median'],23,700,teal,'end')
        t(1144,y,cells[i]['light_rank_median'],23,700,rust,'end')
    t(706,804,'Ties count. The lists now hold 102 and 101.',20,520,muted)
    t(48,877,'Vegetation uses dry season area. Night light uses annual radiance seen from space.',23,560)
    t(48,909,'Both use the median of three years. Grey squares are outside both top 100s. Hatta is excluded.',21,480,muted)
    box(48,934,1104,1,line)
    t(48,965,'Taza Research  ·  taza.ae/research/satellite/green-and-bright/  ·  CC BY 4.0',21,650)
    t(48,993,'Landsat imagery courtesy of the U.S. Geological Survey  ·  EOG VIIRS via WorldPop and OpenLandMap',19,480,muted)
    add('</svg>')
    (OUT/'main.svg').write_text('\n'.join(a)+'\n')
