// Public sample journey only. Run from the repository root.
const {chromium}=require(process.env.VOX_PLAYWRIGHT || '../.local/node_modules/playwright-core')
const assert=require('node:assert/strict'), path=require('node:path'), {spawn,execFileSync}=require('node:child_process'),{once}=require('node:events'),rl=require('node:readline')
const fs=require('node:fs'),os=require('node:os')
const home=fs.mkdtempSync(path.join(os.tmpdir(),'vox-journey-'))
let child,browser
async function run(){
 const pack=path.join(home,'pack.json'),doc=JSON.parse(fs.readFileSync('sample/journey.json','utf8'))
 fs.writeFileSync(pack,JSON.stringify({...doc,apply:true}))
 const tool=(name,arg)=>JSON.parse(execFileSync('python',['-m','vox','--home',home,'toolbot',name,arg],{encoding:'utf8',env:{...process.env,PYTHONUTF8:'1'}}))
 const loaded=tool('journey-import','@'+pack)
 assert.deepEqual(loaded.problems,[])
 const jid=Object.keys(doc.journeys)[0],j=doc.journeys[jid],place=Object.keys(j.places)[0]
 const study=path.join(home,'study.json')
 fs.writeFileSync(study,JSON.stringify({name:'Journey check',widgets:['map','timeline','places','passages','gallery'].map(view=>({type:'journey',journey:jid,view,title:view}))}))
 execFileSync('python',['-c',"import json,sys;from vox import store;db=store.connect(sys.argv[1]);store.save_study(db,json.load(open(sys.argv[2],encoding='utf8')),new=True);db.commit()",home,study],{env:{...process.env,PYTHONUTF8:'1'}})
 child=spawn('python',['-m','vox','--home',home,'serve','--port','0'],{windowsHide:true,stdio:['ignore','pipe','inherit']})
 const url=(await once(rl.createInterface({input:child.stdout}),'line'))[0]
 browser=await chromium.launch({channel:process.env.VOX_BROWSER||'chrome',headless:true})
 const page=await browser.newPage({viewport:{width:1500,height:1000}})
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.setDefaultTimeout(20000)
 await page.goto(url)
 // The index lists the journey and opens its Study.
 await page.locator('[data-act=view][data-val=journeys]').first().click()
 const card=page.locator('dialog .jy-card').first()
 await card.waitFor()
 assert.match(await card.innerText(),new RegExp(j.title))
 await card.click()
 const map=page.locator('[data-journey].jy-map').first()
 await map.locator('.jy-side').waitFor()
 assert.match(await map.innerText(),new RegExp(j.question.slice(0,30).replace(/[.*+?^${}()|[\]\\]/g,'\\$&')))
 // A period narrows the places; a place opens its profile.
 const period=j.periods[0]
 await map.locator('.jy-bar .chip').filter({hasText:period.label}).first().click()
 await map.locator('.jy-bar .chip.on').filter({hasText:period.label}).waitFor()
 await map.locator('.jy-list [data-act=j-place]').first().click()
 await map.locator('article.jy-place h3').waitFor()
 // Every view draws something.
 for(const v of ['timeline','places','passages','gallery']){
  const w=page.locator(`[data-journey].jy-${v}`).first()
  await w.scrollIntoViewIfNeeded()
  await page.waitForFunction(n=>!/Loading/.test(document.querySelector(`[data-journey].jy-${n}`).innerText),v)
  assert.ok((await w.innerText()).trim().length>0,v)
 }
 assert.ok(await page.locator('.jy-timeline .jy-events li').count()>0)
 // Narrow screens do not scroll sideways.
 await page.setViewportSize({width:390,height:844})
 await page.waitForTimeout(500)
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0)
 assert.deepEqual(errors,[])
 console.log('Journey index, map, period, place, four views and narrow view passed',{place})
}
run().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close();if(child&&child.exitCode===null){child.kill();await once(child,'exit')}fs.rmSync(home,{recursive:true,force:true})})
