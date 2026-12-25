// Public sample packages and two invented partner applications only. Run from the repository root.
const {chromium}=require(process.env.VOX_PLAYWRIGHT || '../.local/node_modules/playwright-core')
const assert=require('node:assert/strict'), path=require('node:path'), {spawn,execFileSync}=require('node:child_process'),{once}=require('node:events'),rl=require('node:readline')
const fs=require('node:fs'),os=require('node:os')
const home=fs.mkdtempSync(path.join(os.tmpdir(),'vox-histatlas-')),env={...process.env,PYTHONUTF8:'1'}
let child,browser,apps
const load=(name,file)=>{const p=path.join(home,name+'.json');fs.writeFileSync(p,JSON.stringify({...JSON.parse(fs.readFileSync(file,'utf8')),apply:true}));assert.deepEqual(JSON.parse(execFileSync('python',['-m','vox','--home',home,'toolbot',name,'@'+p],{encoding:'utf8',env})).problems,[])}
async function run(){
 load('journey-import','sample/journey.json');load('econ-import','sample/economy.json');load('atlas-import','sample/atlas.json')
 const study=path.join(home,'study.json'),recipe=JSON.stringify({items:['income'],display:'histline',params:{ents:['ALV','BOR'],years:[1200,1500]}})
 fs.writeFileSync(study,JSON.stringify({name:'Atlas check',widgets:[{type:'atlas',view:'numbers',recipe,relation:'Stands in for it',size:2},{type:'atlas',view:'passage',passage:'canonen:Canon.1.2',seen:'0000',size:1},{type:'atlas',view:'dossier',node:'lending',size:2},{type:'atlas',view:'world',year:'1300',size:3}].map(w=>({title:w.view,...w}))}))
 execFileSync('python',['-c',"import json,sys;from vox import store;db=store.connect(sys.argv[1]);store.save_study(db,json.load(open(sys.argv[2],encoding='utf8')),new=True);db.commit()",home,study],{env})
 apps=spawn('python',['-m','tests.partner_apps'],{windowsHide:true,stdio:['pipe','pipe','inherit']})
 const [econ,text]=JSON.parse((await once(rl.createInterface({input:apps.stdout}),'line'))[0])
 child=spawn('python',['-m','vox','--home',home,'serve','--port','0'],{windowsHide:true,stdio:['ignore','pipe','inherit'],env:{...env,VOX_ECONOLAND:econ,VOX_SCRIPTORIUM:text}})
 const url=(await once(rl.createInterface({input:child.stdout}),'line'))[0]
 browser=await chromium.launch({channel:process.env.VOX_BROWSER||'chrome',headless:true})
 const context=await browser.newContext({viewport:{width:1500,height:1000}}),page=await context.newPage(),errors=[]
 page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(15000)
 const side=page.locator('#atlas-space .ha-side'),title=t=>side.locator('h3').filter({hasText:t}).waitFor()
 // Entry: the year, what happened, and a civilization.
 await page.goto(url);await page.locator('aside [data-act=view][data-val=atlas]').first().click()
 await page.locator('#atlas-space .ha-lanes').waitFor()
 await page.goto(url+'#atlas=@1300');await side.locator('.ha-same').first().waitFor()
 assert.match(await side.innerText(),/The canal opens/)
 await side.locator('.chip').filter({hasText:'The Alvian world'}).click();await title('The Alvian world')
 assert.match(await page.evaluate(()=>location.hash),/#atlas=alvian-world(@|%40)1300/)
 assert.match(await side.locator('.ha-ref.no').innerText(),/Not compared\. No total survives/)
 // Numbers from Econoland, with their kind, their source and the way out.
 const ref=side.locator('[data-ha-ref="a-income"]');await ref.locator('summary').first().click();await ref.locator('svg').first().waitFor()
 assert.match(await ref.innerText(),/Borders of today/);assert.match(await ref.innerText(),/reconstruction/)
 await ref.locator('.ha-values [data-act=h-point]').first().click();await page.locator('dialog .ec-fact').waitFor()
 assert.match(await page.locator('dialog').innerText(),/Few parishes/);await page.keyboard.press('Escape')
 // A theme, a passage with its original beside it, and the text itself in the other application.
 await side.locator('[data-act=h-clear]').first().click();await side.locator('.chip').filter({hasText:'May one lend'}).click();await title('May one lend')
 assert.match(await side.locator('[data-ha-ref="l-canon"] .ha-rel').innerText(),/no link shown/i);assert.match(await side.locator('[data-ha-ref="l-reply"] .ha-rel').innerText(),/link documented/i)
 await side.locator('[data-ha-ref="l-canon"] summary').first().click();const pair=side.locator('[data-ha-ref="l-canon"] .ha-text');await pair.nth(1).waitFor()
 assert.match(await pair.nth(1).innerText(),/Nemo pecuniam/)
 const [there]=await Promise.all([context.waitForEvent('page'),side.locator('[data-ha-ref="l-canon"] .ha-out').click()])
 await there.waitForLoadState();assert.equal(there.url(),text+'/#canonen:Canon.1.2');await there.close()
 // Search by an old name, a text that moved, and the way back.
 await page.fill('#atlas-q','portus');await side.locator('.jy-row').filter({hasText:'Alvia'}).first().click();await title('Alvia')
 assert.match(await side.innerText(),/Portus Albus/)
 await page.fill('#atlas-q','translator');await side.locator('.jy-row').first().click();await title('The harbour book is translated')
 assert.match(await side.innerText(),/not the road that was travelled/)
 await side.locator('[data-act=h-back]').click();await title('translator')   // Back is the list the reader came from.
 // The visitor's own comparison, kept in a Study.
 await page.keyboard.press('Escape');assert.equal(await page.locator('#atlas-space').isVisible(),false)
 await page.locator('aside [data-act=study]').filter({hasText:'Atlas check'}).click()
 const w=page.locator('[data-ha]');await w.nth(0).locator('svg').first().waitFor()
 assert.match(await w.nth(1).innerText(),/source has changed since this reference was saved/)
 await page.locator('aside [data-act=view][data-val=atlas]').first().click();await page.locator('#atlas-space [data-act=h-build]').click();await side.locator('.ha-build .primary').click();await side.locator('.ha-answer svg, .ha-answer .ec-why, .ha-answer .empty').first().waitFor()
 assert.match(await side.locator('.ha-answer').innerText(),/Not in the library/)
 await side.locator('.ha-build select[name=ents]').selectOption(['ALV','BOR']);await side.locator('.ha-build .primary').click();await side.locator('.ha-answer svg').first().waitFor()
 await side.locator('.ha-answer [data-act=h-pin]').click();await page.waitForFunction(()=>document.querySelectorAll('[data-ha]').length===5)
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(200)
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0)
 await page.setViewportSize({width:1500,height:1000});await page.keyboard.press('Escape')
 // Both applications stop. The Study stays readable, and says what is missing.
 apps.kill();await once(apps,'exit');child.kill();await once(child,'exit')
 child=spawn('python',['-m','vox','--home',home,'serve','--port',new URL(url).port],{windowsHide:true,stdio:['ignore','pipe','inherit'],env:{...env,VOX_ECONOLAND:'',VOX_SCRIPTORIUM:''}})
 await once(rl.createInterface({input:child.stdout}),'line')
 await page.goto(url);await page.reload();await page.locator('aside [data-act=study]').filter({hasText:'Atlas check'}).click()
 await w.nth(0).locator('.ha-absent').waitFor();assert.match(await w.nth(0).innerText(),/Econoland is not running\. The reference is kept/)
 assert.match(await w.nth(0).innerText(),/ALV, BOR/);assert.match(await w.nth(1).innerText(),/Scriptorium is not running/)
 assert.equal(await w.count(),5)
 const r=await context.request.get(url+'open/econoland?to=history=library');assert.equal(r.status(),503);assert.match(await r.text(),/Econoland is not running/)
 assert.deepEqual(errors,[])
 console.log('Entry, chronology, numbers, provenance, passages, handoff, search, movement, saving and absence passed')
}
run().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close();for(const c of [child,apps])if(c&&c.exitCode===null&&c.signalCode===null){c.kill();await once(c,'exit')}fs.rmSync(home,{recursive:true,force:true})})
