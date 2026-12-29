(()=>{
'use strict'
const rows=@@cells@@, $=id=>document.getElementById(id), canvas=$('map'), ctx=canvas.getContext('2d')
const buttons=[...document.querySelectorAll('[data-k]')]
const mid=(a,b,c)=>a+b+c-Math.max(a,b,c)-Math.min(a,b,c)
const point=(e,n)=>[(e-288)*14+34,(2803-n)*14+32]
const hex=['#D0E1DF','#00776F','#E86832','#3747A4']
const fmt=n=>Number(n).toLocaleString('en-US',{maximumFractionDigits:2})
let cells,shared,index,selected,mode,pinned
const candidates=[...document.querySelectorAll('[data-cell]')]
const tags=['Neither list','Green list only','Night list only','Both lists']
function reading(r,start){
 const [a,b,c]=r.slice(start,start+3)
 if(mode==='mean')return (a+b+c)/3
 if(mode[0]==='2')return r[start+Number(mode)-2022]
 return mid(a,b,c)
}
function rank(key,field){
 cells.sort((a,b)=>b[key]-a[key]||a.id.localeCompare(b.id))
 let num=0
 cells.forEach((row,i)=>{
  if(!i||row[key]!==cells[i-1][key])num=i+1
  row[field]=num
 })
}
function setup(){
 mode=$('measure').value
 cells=rows.filter(row=>mode!=='all_land'||row[3]===100).map(r=>{
  const [e,n,area]=r, [x,y]=point(e,n)
  const g=reading(r,4),b=reading(r,7)
  return {id:'E'+e+'N'+n,x,y,e,n,g:mode==='share'?g*100/area:g/100,b:b/10}
 })
 rank('g','gv')
 rank('b','bv')
 update()
}
function update(){
 const k=Number($('limit').value)
 $('position').value=String(k)
 buttons.forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.k)===k)))
 let vg=0,vl=0,minG=Infinity,minB=Infinity
 cells.forEach(c=>{
  c.kind=(c.gv<=k?1:0)+(c.bv<=k?2:0)
  if(c.kind&1){vg++;minG=Math.min(minG,c.g)}
  if(c.kind&2){vl++;minB=Math.min(minB,c.b)}
 })
 shared=cells.filter(c=>c.kind===3).sort((a,b)=>Math.max(a.gv,a.bv)-Math.max(b.gv,b.bv)||a.id.localeCompare(b.id))
 index=-1
 selected=null
 $('match').textContent=shared.length+(shared.length===1?' square':' squares')+' in both'
 $('coverage').textContent='Green list '+vg+' · Night list '+vl+' · '+fmt(cells.length)+' eligible'
 $('greenMin').textContent=fmt(minG)+(mode==='share'?'%':' ha')
 $('lightMin').textContent=fmt(minB)
 $('map').setAttribute('aria-label','Dubai, '+$('measure').selectedOptions[0].textContent+'. Rank limit '+k+'. '+$('match').textContent+'. '+$('coverage').textContent)
 $('next').disabled=shared.length===0
 $('next').textContent=shared.length?'Inspect shared square':'No shared squares'
 $('readout').textContent=(vg>k||vl>k)?'A tie crosses this cutoff. Everyone with the same reading keeps the same rank.':'No tie crosses this cutoff. Both lists have exactly '+k+(k===1?' entry.':' entries.')
 for(const b of candidates){
  const c=cells.find(r=>r.id===b.dataset.cell)
  b.querySelector('span').textContent='Green '+c.gv+' · Night '+c.bv
  b.querySelector('span:last-child').textContent=tags[c.kind]
  b.setAttribute('aria-pressed',String(c.id===pinned))
 }
 if(pinned)inspect(cells.find(r=>r.id===pinned))
 else draw()
}
function draw(){
 ctx.clearRect(0,0,canvas.width,canvas.height)
 for(const kind of [0,1,2,3]){
  ctx.fillStyle=hex[kind]
  ctx.beginPath()
  for(const c of cells){
   if(c.kind!==kind)continue
   const {x,y}=c
   if(kind===2){ctx.moveTo(x+6.9,y);ctx.arc(x,y,6.9,0,Math.PI*2)}
   else if(kind===3){
    ctx.moveTo(x-13,y);ctx.lineTo(x,y+13);ctx.lineTo(x+13,y);ctx.lineTo(x,y-13);ctx.closePath()
   }else ctx.rect(x-6,y-6,12,12)
  }
  if(kind===3){ctx.strokeStyle='#FFFFFF';ctx.lineWidth=6;ctx.stroke()}
  ctx.fill()
 }
 ctx.fillStyle='#45626C';ctx.font='bold 35px Arial';ctx.fillText('N',50,78)
 ctx.beginPath();ctx.moveTo(62,91);ctx.lineTo(46,139);ctx.lineTo(62,130);ctx.lineTo(78,139);ctx.fill()
 ctx.font='500 37px Arial';ctx.fillText('Arabian Gulf',102,239)
 ctx.fillStyle='#0E2A33';ctx.fillRect(71,1095,140,5);ctx.fillRect(71,1080,4,20);ctx.fillRect(207,1080,4,20)
 ctx.font='600 35px Arial';ctx.fillText('10 km',96,1066)
 if(selected){
  ctx.beginPath();ctx.arc(selected.x,selected.y,22,0,Math.PI*2)
  ctx.lineWidth=10;ctx.strokeStyle='white';ctx.stroke()
  ctx.lineWidth=5;ctx.strokeStyle='#0E2A33';ctx.stroke()
 }
}
function inspect(c){
 selected=c
 pinned=candidates.some(b=>b.dataset.cell===c.id)?c.id:null
 for(const b of candidates)b.setAttribute('aria-pressed',String(b.dataset.cell===pinned))
 const name=document.createElement('strong')
 name.textContent=c.id+' · '+tags[c.kind]
 $('readout').replaceChildren(name,document.createElement('br'), 'Green '+fmt(c.g)+(mode==='share'?'%':' ha')+' (rank '+fmt(c.gv)+'). Night '+fmt(c.b)+' nW/cm²/sr (rank '+fmt(c.bv)+').')
 draw()
}
for(const b of candidates)b.onclick=()=>{
 const c=cells.find(row=>row.id===b.dataset.cell)
 inspect(c)
 const frame=canvas.getBoundingClientRect()
 if(frame.top<0||frame.bottom>window.innerHeight)canvas.scrollIntoView({block:'center'})
}
canvas.addEventListener('click',event=>{
 const box=canvas.getBoundingClientRect(),x=(event.clientX-box.left)*canvas.width/box.width,y=(event.clientY-box.top)*canvas.height/box.height
 let nearest=null,d=Infinity
 for(const c of cells){
  const distance=Math.hypot(c.x-x,c.y-y)
  if(distance<d){nearest=c;d=distance}
 }
 if(d<=11)inspect(nearest)
})
$('next').onclick=()=>{
 if(!shared.length)return
 index=(index+1)%shared.length
 inspect(shared[index])
 $('next').textContent=shared.length>1?'Next shared square':'Shared square'
}
$('limit').oninput=update
$('measure').onchange=setup
buttons.forEach(b=>b.onclick=()=>{$('limit').value=b.dataset.k;update()})
$('reset').onclick=()=>{pinned=null;$('measure').value='median';$('limit').value='100';setup()}
setup()
$('lab').hidden=false
})()
