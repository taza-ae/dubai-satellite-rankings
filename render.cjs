const { chromium } = require('playwright')
const fs = require('node:fs'), path = require('node:path')
const dir=path.resolve(__dirname,'public')
;(async()=>{
 const browser=await chromium.launch(process.env.BROWSER_BIN?{executablePath:process.env.BROWSER_BIN}:{})
 try{
  const page=await browser.newPage({viewport:{width:1200,height:1015},deviceScaleFactor:2})
  await page.setContent('<!doctype html><html lang="en"><meta charset="utf-8"><body style="margin:0"><main>'+fs.readFileSync(path.join(dir,'main.svg'),'utf8')+'</main></body></html>')
  const errs=await page.evaluate(()=>{
    const ts=[...document.querySelectorAll('main text')],bad=[]
    for(const [i,node] of ts.entries()){
      const a=node.getBoundingClientRect()
      if(a.x<0||a.right>1200||a.y<0||a.bottom>1015)bad.push(node.textContent)
      for(const f of ts.slice(i+1)){
        const b=f.getBoundingClientRect()
        if(Math.min(a.right,b.right)>Math.max(a.x,b.x)&&Math.min(a.bottom,b.bottom)>Math.max(a.y,b.y))bad.push([node.textContent,f.textContent])
      }
    }
    return bad
  })
  if(errs.length)throw Error(JSON.stringify(errs))
  await page.locator('main>svg').screenshot({path:path.join(dir,'main.png')})
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
