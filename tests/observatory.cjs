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
const wait=async s=>page.locator(s).first().waitFor({state:"visible",timeout:6000})
const act=a=>'[data-act="'+a+'"]'
const submit='dialog form button.primary'
const see=async (s,txt)=>assert.ok((await page.locator(s).first().innerText()).includes(txt),txt)
const enter='[data-act="view"][data-val="observatory"]'
const fill=(name,value)=>page.fill('dialog [name="'+name+'"]',value)
async function run(){
 await start()
 browser=await chromium.launch({channel:process.env.VOX_BROWSER||"chrome",headless:true})
 page=await browser.newPage({viewport:{width:1440,height:1000}})
 page.setDefaultTimeout(9000)
 page.on("pageerror",err=>errors.push(err.message))
 page.on("response",r=>{if(r.status()>=400)console.log(r.status(),r.url())})
 await page.goto(url);await wait(".newsroom")
 await click('nav button');await click('.matrix .cell');await click('dialog .headline');await wait('dialog mark')
 const passage=await page.innerText('dialog mark')
 await click('dialog '+act('o-start'))
 await fill('title','Do observed changes lead the index?')
 await fill('hypotheses','The shift comes first.\nThe indicator already leads.')
 await page.getByText('Variables and laboratory tests').click()
 await click(act('o-variable'));await fill('name','Index');await fill('series','fixture:price')
 await click(act('o-test'));await fill('items','fixture:price')
 await page.fill('fieldset [name=title]','Check observed index')
 await click(submit);await wait('.o-page')
 await see('.o-source',passage)
 assert.equal(await page.locator('.o-hyp').count(),2)
 await click(act('o-export'))
 const dl=page.waitForEvent('download');await click(submit)
 const file=await dl,plan=JSON.parse(fs.readFileSync(await file.path()))
 assert.equal(plan.schema,'vox-research/1')
 assert.ok(!('quote' in plan.evidence[0]))
 assert.equal(plan.question.tests[0].items[0],'fixture:price')
 await click(act('o-edit'));await fill('title','A revised question');await fill('reason','Added a benchmark')
 await click(submit);await wait('.o-sky h1:text-is("A revised question")')
 await click(act('o-revision')+'[data-val="1"]');await wait('.o-sky h1:text-is("Do observed changes lead the index?")')
 await click('.o-source '+act('evidence'));await click(act('o-forecast'))
 await fill('title','An imprecise horizon');await fill('event','Policy changes');await fill('criteria','Date unavailable')
 await page.selectOption('dialog [name=status]','ambiguous');await click(submit)
 await wait('.o-sky h1:text-is("An imprecise horizon")')
 await see('.o-page',passage)
 await page.reload();await wait(".o-page");await see(".o-page",passage);await click(enter)
 await wait('.o-head');await see('.o-grid','A revised question')
 await click('[data-act="o-list"][data-val="forecast"]')
 await wait('.o-head:text-is("An imprecise horizon")')
 await page.setViewportSize({width:390,height:844})
 await click('.o-head');await wait('.o-page')
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
 assert.deepEqual(errors,[])
 console.log("Observatory passage, revision, export, forecast, refresh and mobile checks passed")
}
run().catch(async err=>{
 console.error(err,errors,await page?.evaluate(()=>[document.querySelector('dialog')?.innerText.slice(-750),document.querySelector('#toast').textContent,[...document.querySelectorAll(':invalid')].map(x=>x.name),document.querySelector('h1')?.innerText]))
 process.exitCode=1
}).finally(async()=>{await browser?.close();await stop()})
