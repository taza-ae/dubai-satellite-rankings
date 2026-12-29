/* Exercise the offline page, including all public rank controls. */
const {chromium}=require('playwright')
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const base=path.resolve(__dirname,'public')
const rows=fs.readFileSync(path.join(base,'data.csv'),'utf8').trim().split('\n').slice(1).map(x=>x.split(','))
;(async()=>{
 const browser=await chromium.launch(process.env.BROWSER_BIN?{executablePath:process.env.BROWSER_BIN}:{})
 try{
  for(const width of [320,390,760,980,1280]){
   const page=await browser.newPage({viewport:{width,height:1024}})
   const errs=[]
   page.on('pageerror',e=>errs.push(e.message))
   page.on('request',r=>{if(!r.url().startsWith('file:'))errs.push(r.url())})
   await page.goto('file://'+path.join(base,'index.html'))
   const heading=await page.locator('#match').textContent()
   assert.equal(heading,'2 squares in both')
   assert.equal(await page.locator('#summary').isVisible(),true)
   const over=await page.evaluate(()=>Array.from(document.querySelectorAll('body *:not(.skip)')).filter(e=>e.getBoundingClientRect().right>window.innerWidth+.5).map(e=>e.tagName+'.'+e.className))
   assert.deepEqual(over,[])
   await page.click('[data-k="101"]')
   assert.equal(await page.locator('#match').textContent(),'4 squares in both')
   assert.match(await page.locator('#coverage').textContent(),/102 · Night list 101/)
   for (const [id,before] of [['E327N2789','Green list only'],['E329N2791','Night list only']]){
    await page.click('[data-k="100"]')
    await page.click('[data-cell="'+id+'"]')
    assert.ok((await page.locator('#readout').textContent()).includes(id+' · '+before))
    await page.click('[data-k="101"]')
    assert.ok((await page.locator('#readout').textContent()).includes(id+' · Both lists'))
   }
   await page.click('#next')
   assert.match(await page.locator('#readout').textContent(),/E328N2791/)
   await page.click('#next')
   assert.match(await page.locator('#readout').textContent(),/E314N2776/)
   await page.click('#next')
   assert.match(await page.locator('#readout').textContent(),/E327N2789/)
   await page.click('#next')
   assert.match(await page.locator('#readout').textContent(),/E329N2791/)
   await page.selectOption('#measure','2024')
   assert.match(await page.locator('#match').textContent(),/^3 /)
   await page.click('#reset')
   await page.click('[data-k="25"]')
   assert.equal(await page.locator('#next').isDisabled(),true)
   await page.click('#reset')
   const b=await page.locator('#map').boundingBox()
   await page.locator('#map').click({position:{x:b.width*594/1230,y:b.height*200/1170}})
   assert.match(await page.locator('#readout').textContent(),/E328N2791/)
   if(width===1280){
    const failures=await page.evaluate(rows=>{
     const $=id=>document.getElementById(id), misses=[]
     for(const [mode,num,total,green,bright,both,,,g,unit,b] of rows){
      if(Number(num)>200)continue
      if($('measure').value!==mode){$('measure').value=mode;$('measure').dispatchEvent(new Event('change'))}
      $('limit').value=num;$('limit').dispatchEvent(new Event('input'))
      const report=$('coverage').textContent
      const diff=(el,n)=>Math.abs(parseFloat($(el).textContent)-Number(n))>.00501
      if(!$('match').textContent.startsWith(both+' ')||report!=='Green list '+green+' · Night list '+bright+' · '+Number(total).toLocaleString('en-US')+' eligible'||diff('greenMin',g)||diff('lightMin',b))misses.push(mode+' '+num)
     }
     return misses
    },rows)
    assert.deepEqual(failures,[])
    console.log('All 1,400 interactive options match the CSV')
   }
   assert.deepEqual(errs,[])
   console.log('PASS',width)
   await page.close()
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
