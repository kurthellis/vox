// Public sample package only. Run from the repository root.
const {chromium}=require(process.env.VOX_PLAYWRIGHT || '../.local/node_modules/playwright-core')
const assert=require('node:assert/strict'), path=require('node:path'), {spawn,execFileSync}=require('node:child_process'),{once}=require('node:events'),rl=require('node:readline')
const fs=require('node:fs'),os=require('node:os')
const home=fs.mkdtempSync(path.join(os.tmpdir(),'vox-economy-')),env={...process.env,PYTHONUTF8:'1'}
let child,browser
const load=(name,file)=>{const p=path.join(home,name+'.json');fs.writeFileSync(p,JSON.stringify({...JSON.parse(fs.readFileSync(file,'utf8')),apply:true}));assert.deepEqual(JSON.parse(execFileSync('python',['-m','vox','--home',home,'toolbot',name,'@'+p],{encoding:'utf8',env})).problems,[])}
async function run(){
 load('journey-import','sample/journey.json');load('econ-import','sample/economy.json')
 const study=path.join(home,'study.json')
 fs.writeFileSync(study,JSON.stringify({name:'Prices check',widgets:[{type:'histecon',view:'compare',item:'wheat-days',size:3},{type:'histecon',view:'afford',wage:'alvia-wage',size:2},{type:'histecon',view:'coverage',size:2},{type:'histecon',view:'thread',item:'grain',size:3},{type:'histecon',view:'facts',society:'Alvia',size:2},{type:'histecon',view:'factors',size:2},{type:'journey',journey:'narrow-sea',view:'map',size:3}].map(w=>({title:w.view,...w}))}))
 execFileSync('python',['-c',"import json,sys;from vox import store;db=store.connect(sys.argv[1]);store.save_study(db,json.load(open(sys.argv[2],encoding='utf8')),new=True);db.commit()",home,study],{env})
 child=spawn('python',['-m','vox','--home',home,'serve','--port','0'],{windowsHide:true,stdio:['ignore','pipe','inherit']})
 const url=(await once(rl.createInterface({input:child.stdout}),'line'))[0]
 browser=await chromium.launch({channel:process.env.VOX_BROWSER||'chrome',headless:true})
 const page=await browser.newPage({viewport:{width:1500,height:1000}}),errors=[]
 page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(6000)
 await page.goto(url)
 await page.locator('aside [data-act=study]').filter({hasText:'Prices check'}).click()
 // A comparison opens into its arithmetic, and a refused row says why.
 const cmp=page.locator('[data-histecon] .ec-cmp').first();await cmp.waitFor()
 assert.equal(await cmp.locator('details.ec-row').count(),2)
 assert.match(await cmp.locator('.ec-row.no').innerText(),/No wage survives/)
 await cmp.locator('details.ec-row summary').first().click()
 assert.match(await cmp.locator('.ec-work').first().innerText(),/1 bushel alvia = 30 l/)
 await cmp.locator('[data-act=e-log]').click()
 assert.match(await page.locator('.ec-cmp .ec-key').first().innerText(),/Logarithmic scale\./)
 await page.locator('[data-histecon] .ec-cmp [data-act=e-sort]').first().click()
 assert.match(await page.locator('.ec-cmp .ec-row').first().innerText(),/Alvia, about 1400/)
 // What a day buys follows the chosen wage.
 const buys=page.locator('[data-histecon] .ec-afford').first();await buys.scrollIntoViewIfNeeded()
 assert.match(await buys.innerText(),/40 days/)
 await buys.locator('select').selectOption('borea-wage')
 await page.locator('.ec-afford').filter({hasText:'4 days'}).waitFor()
 // An observation opens with its limits; a thread point selects its stop.
 await page.locator('.ec-wage [data-act=e-fact]').first().click();await page.locator('dialog .ec-orig').waitFor()
 assert.match(await page.locator('dialog').innerText(),/Limits/);await page.keyboard.press('Escape')
 const thread=page.locator('.ec-thread').first();await thread.scrollIntoViewIfNeeded()
 await thread.locator('.ec-node').first().click();assert.equal(await page.locator('.ec-stop.on').count(),1);assert.equal(await page.locator('.ec-arc.on').count(),1)
 // The journey offers its threads and the prices at a place.
 const map=page.locator('[data-journey] .jy-side').first();await map.scrollIntoViewIfNeeded();await map.locator('[data-act=e-opent]').waitFor()
 await map.locator('.jy-list [data-act=j-place]').first().click();await map.locator('.ec-here [data-act=e-fact]').first().waitFor()
 // Workspace: every tab draws, search works, Escape closes.
 await page.locator('aside [data-act=view][data-val=economics]').click()
 for(const [t,css] of [['overview','.ec-grid'],['compare','.ec-card'],['afford','.ec-afford'],['facts','.ec-table'],['thread','.ec-card'],['factors','.ec-table']]){await page.locator(`#econ-space [data-act=e-tab][data-val=${t}]`).click();await page.locator('#econ-space '+css).first().waitFor()}
 await page.fill('#econ-q','cloth');await page.locator('#econ-space .ec-table [data-act=e-fact]').filter({hasText:'Woollen'}).waitFor();await page.waitForFunction(()=>document.querySelectorAll('#econ-space .ec-table [data-act=e-fact]').length===1)
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(200)
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0)
 await page.keyboard.press('Escape');assert.equal(await page.locator('#econ-space').isVisible(),false)
 assert.deepEqual(errors,[])
 console.log('Comparison, affordability, observation, thread, journey links and workspace passed')
}
run().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close();if(child&&child.exitCode===null){child.kill();await once(child,'exit')}fs.rmSync(home,{recursive:true,force:true})})
