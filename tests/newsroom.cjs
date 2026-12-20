// Repeatable integration test. Uses an isolated Chrome profile, process and workspace.
const path = require("node:path")
const fs = require("node:fs")
const {spawn} = require("node:child_process")
const {once} = require("node:events")
const readline = require("node:readline")
const assert = require("node:assert/strict")
const {chromium} = require(process.env.VOX_PLAYWRIGHT || "../.local/node_modules/playwright-core")
const dir = path.resolve(__dirname,"..")
const target = path.join(dir,".local","evidence")
fs.mkdirSync(target,{recursive:true})
const home=fs.mkdtempSync(path.join(dir,".local","browser-"))
let child, browser, url, page
const errors=[], timings={}
async function start(){
 const t=performance.now()
 child=spawn("python",["-m","vox","--home",home,"serve","--port","0"],{cwd:dir,windowsHide:true,stdio:["ignore","pipe","inherit"]})
 url=(await once(readline.createInterface({input:child.stdout}),"line"))[0]
 timings.server_ms=Math.round(performance.now()-t)
}
async function stop(){
 if(child&&child.exitCode===null&&child.signalCode===null){child.kill();await once(child,"exit")}
}
const click=async s=>page.locator(s).first().click()
const shot=async name=>{
 await page.evaluate(async()=>{await Promise.all([...document.images].filter(i=>i.getBoundingClientRect().top<innerHeight).map(i=>i.decode().catch(()=>{})))})
 await page.screenshot({path:path.join(target,name+".png")})
}
const wait=async s=>page.locator(s).first().waitFor({state:"visible",timeout:6000})
const act=a=>'[data-act="'+a+'"]'
const submit='dialog form button.primary'
const see=async (s,txt)=>assert.ok((await page.locator(s).first().innerText()).includes(txt),txt)
const tab=v=>click(act('n-tab')+'[data-val="'+v+'"]')
const input=(key,val)=>page.fill('dialog [name="'+key+'"]',val)
const close=()=>page.keyboard.press('Escape')
const shown=async s=>page.getByText(s,{exact:false}).first().waitFor({state:'visible'})
async function run(){
 await start()
 browser=await chromium.launch({channel:process.env.VOX_BROWSER||"chrome",headless:true})
 page=await browser.newPage({viewport:{width:1340,height:940}})
 page.setDefaultTimeout(16000)
 page.on("pageerror",err=>errors.push(err.message))
 page.on("response",r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
 await page.goto(url);await wait('.newsroom')
 await tab('network');await wait('.newsroom .dispatch')
 await click('button.primary'+act('n-channel'));await input('name','Test journal')
 await input('topics','Investment, Measurement');await click(submit)
 await shown('Test journal')
 const journal=page.locator('.dispatch').filter({hasText:'Test journal'})
 await journal.locator(act('n-toggle')).click();await journal.getByText('Enable',{exact:true}).waitFor()
 await journal.locator(act('n-toggle')).click();await journal.getByText('Pause',{exact:true}).waitFor()
 await journal.locator(act('n-channel')).click();await input('region','Global');await click(submit)
 await shown('Global')
 await click(act('n-new'));await input('title','Field measurement');await input('url','https://example.org/field')
 await input('byline','Editor');await input('published','2024-04-24');await click(submit)
 await wait('.review-sheet');await click(act('n-inspect'));await page.locator('dialog .desk-kind').filter({hasText:/^inspection$/i}).waitFor()
 await click(act('n-text'))
 const pack={schema:'vox/1',source:{title:'Field measurement',rights:'test'},passages:[{id:'p',speaker:'Rae',text:'The second measurement failed.'}],statements:[{passage:'p',headline:'Check calibration',minor:true,kind:'firsthand account',tags:['Measurement']}]}
 await input('body',JSON.stringify(pack));await page.check('dialog [name=permitted]');await click(submit)
 await shown('Check calibration');await page.check('dialog [name=dest][value=tech]');await click(submit)
 await page.locator('dialog[open]').waitFor({state:'hidden'})
 await tab('watch');await click('button.primary'+act('n-watch'));await input('name','Instrument tests')
 await input('terms','measurement');await click(submit);await shown('Instrument tests')
 await click(act('n-pause'));await shown('Resume');await click(act('n-pause'));await click(act('n-watchopen'))
 await wait('.desk-search');await shown('Check calibration');assert.match(await page.locator('.dispatch').first().innerText(),/reviewed/i)
 await tab('brief');await wait('.brief-form')
 await page.fill('.brief-form [name=name]','First reading');await click('.brief-form button.primary')
 await shown('Saved selection');await see('h2','First reading')
 await click('.dispatch .story-title');await click(act('n-correct'));await input('title','New measurement');await click(submit)
 await page.locator('dialog[open]').waitFor({state:'hidden'})
 await click(act('n-rebrief'));await wait('.brief-form')
 await tab('history');await click(act('n-recover'));await shown('recovered')
 await click(act('n-options'));await page.uncheck('dialog [name=channels]');await click(submit)
 await page.locator('dialog[open]').waitFor({state:'hidden'})
 await stop();await start();await page.goto(url);await wait('.newsroom');await shown('Check calibration')
 await tab('brief');await click(act('n-openbrief'));await shown('Saved selection')
 await click('.story-title');await seeAfter('New measurement')
 await close();await page.setViewportSize({width:390,height:844})
 for(const v of ['today','inbox','network','watch','brief','history']){
   await tab(v);await wait('.desk-nav [data-val="'+v+'"].current')
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'mobile '+v)
 }
 assert.deepEqual(errors,[])
 console.log('Newsroom browser checks passed',timings)
}
async function seeAfter(txt){await page.locator('dialog h2').filter({hasText:txt}).first().waitFor()}
run().catch(async err=>{
 console.error(err,errors)
 if(page)console.error((await page.locator('body').innerText()).slice(-830))
 process.exitCode=1
}).finally(async()=>{
 // Release the disposable server even if Chrome takes time to close on Windows.
 await stop()
 try{if(page&&!page.isClosed())await page.close()}
 finally{await browser?.close()}
})
