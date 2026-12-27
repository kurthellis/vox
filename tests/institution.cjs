// Public sample packages and two invented partner applications only. Run from the repository root.
const {chromium}=require(process.env.VOX_PLAYWRIGHT || '../.local/node_modules/playwright-core')
const assert=require('node:assert/strict'), path=require('node:path'), {spawn,execFileSync}=require('node:child_process'),{once}=require('node:events'),rl=require('node:readline')
const fs=require('node:fs'),os=require('node:os')
const home=fs.mkdtempSync(path.join(os.tmpdir(),'vox-institution-')),env={...process.env,PYTHONUTF8:'1'}
let child,browser,apps
const load=(name,file)=>{const p=path.join(home,name+'.json');fs.writeFileSync(p,JSON.stringify({...JSON.parse(fs.readFileSync(file,'utf8')),apply:true}));assert.deepEqual(JSON.parse(execFileSync('python',['-m','vox','--home',home,'toolbot',name,'@'+p],{encoding:'utf8',env})).problems,[])}
async function run(){
 load('journey-import','sample/journey.json');load('econ-import','sample/economy.json');load('inst-import','sample/institution.json')
 const study=path.join(home,'study.json')
 fs.writeFileSync(study,JSON.stringify({name:'Power check',widgets:[{view:'structure',inst:'sample-council',year:'1300',size:2},{view:'compare',inst:'sample-council,sample-guild',size:3},{view:'holders',year:'1300',size:1},{view:'network',inst:'sample-council',size:2},{view:'map',inst:'sample-council,sample-guild',size:2}].map(w=>({type:'institution',title:w.view,...w}))}))
 execFileSync('python',['-c',"import json,sys;from vox import store;db=store.connect(sys.argv[1]);store.save_study(db,json.load(open(sys.argv[2],encoding='utf8')),new=True);db.commit()",home,study],{env})
 apps=spawn('python',['-m','tests.partner_apps'],{windowsHide:true,stdio:['pipe','pipe','inherit']})
 const [econ,text]=JSON.parse((await once(rl.createInterface({input:apps.stdout}),'line'))[0])
 child=spawn('python',['-m','vox','--home',home,'serve','--port','0'],{windowsHide:true,stdio:['ignore','pipe','inherit'],env:{...env,VOX_ECONOLAND:econ,VOX_SCRIPTORIUM:text}})
 const url=(await once(rl.createInterface({input:child.stdout}),'line'))[0]
 browser=await chromium.launch({channel:process.env.VOX_BROWSER||'chrome',headless:true})
 const context=await browser.newContext({viewport:{width:1500,height:1000}}),page=await context.newPage(),errors=[]
 page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(20000)
 const space=page.locator('#inst-space'),pane=space.locator('.in-pane'),tab=k=>space.locator(`.in-tabs [data-val="space|${k}"]`).click()
 const title=t=>pane.locator('h1').filter({hasText:t}).waitFor(),hash=()=>page.evaluate(()=>decodeURIComponent(location.hash))
 const year=y=>space.locator('[data-in-year]').evaluate((n,y)=>{n.value=y;n.dispatchEvent(new Event('input',{bubbles:true}))},y)
 // Entry, search by office, and one institution.
 await page.goto(url);await page.locator('aside [data-act=view][data-val=institutions]').first().click();await title('Institutions and power')
 await space.locator('.in-all g').first().waitFor();await page.fill('#inst-q','reeve');await space.locator('.in-row').filter({hasText:'office: Harbour reeve'}).click();await title('Harbour Council')
 assert.match(await pane.innerText(),/What the sources cannot show/)
 // Its offices, one of them, its holders, and a year in which it did not exist yet.
 await tab('structure');await pane.locator('.in-box').filter({hasText:'Harbour reeve'}).click()
 const office=pane.locator('.in-detail');await office.locator('h3').filter({hasText:'Harbour reeve'}).waitFor()
 assert.match(await office.innerText(),/Appointed by\s+The Twelve/);assert.match(await office.innerText(),/Mira of Alvia[\s\S]*Oren of Borea/)
 assert.match(await pane.locator('.in-box.out').innerText(),/The Crown of Alvia/)
 await office.locator('[data-act=i-part][data-val="space|"]').click()
 await year(1220);await pane.locator('.in-box').filter({hasText:'Harbour reeve'}).waitFor({state:'detached'})
 assert.match(await pane.innerText(),/Recorded for other periods: Harbour reeve/);assert.match(await hash(),/#inst=sample-council@1220/)
 await year(1300);await tab('dossier');await pane.getByText('In 1300').waitFor();assert.match(await pane.locator('.jy-people').innerText(),/Mira/)
 // Six dimensions stay apart. What is not known is said.
 await tab('powers');for(const d of ['formal authority','economic power','organizational power','social and cultural power','informational power','political power'])assert.match((await pane.innerText()).toLowerCase(),new RegExp(d));assert.match(await pane.innerText(),/not added up/);assert.match(await pane.innerText(),/Limited by The crown can annul a rate/)
 // Time, and a change that moves the year.
 await tab('timeline');await pane.locator('.in-changes [data-act=i-year]').first().click();await page.waitForFunction(()=>/@1210/.test(decodeURIComponent(location.hash)))
 await space.locator('[data-in-any]').check();assert.doesNotMatch(await hash(),/@/)
 // Places, by what was done there.
 await tab('map');await pane.locator('h3').filter({hasText:'Authority claimed, not shown'}).waitFor();assert.match(await pane.innerText(),/Borea never paid/)
 // Amounts: its setting from Historical Economics and a series read from Econoland, with the way out.
 await tab('money');await pane.locator('.in-fact').first().click();await page.locator('dialog .ec-fact').waitFor();await page.keyboard.press('Escape')
 await pane.locator('details.ha-ref summary').first().click();await pane.locator('details.ha-ref svg').first().waitFor();assert.match(await pane.innerText(),/The country, not the council/)
 // An ideal is labelled as one, and its words come from Scriptorium.
 await tab('texts');assert.match(await pane.innerText(),/An ideal, not a description of practice/);await pane.locator('details.ha-ref summary').first().click();await pane.locator('.ha-text').first().waitFor()
 // Relations: direction, evidence, and the way on.
 await tab('network');await pane.locator('.in-node').filter({hasText:'The Crown of Alvia'}).click();await pane.locator('.in-detail h3').filter({hasText:'The Crown of Alvia'}).waitFor()
 assert.match(await pane.innerText(),/not how powerful/);await pane.locator('.in-node').filter({hasText:'Weighers of Borea'}).click();await pane.locator('.in-detail [data-act=i-go]').click();await title('Weighers of Borea')
 // A person, in Biography, and back to the office.
 await tab('people');await pane.locator('.in-person button').filter({hasText:'Oren'}).click();const bio=page.locator('#bio-space');await bio.locator('.in-opener').waitFor()
 assert.match(await bio.locator('.in-opener').innerText(),/Weighers of Borea[\s\S]*Harbour Council of Alvia/)
 await bio.locator('.in-opener [data-act=i-open]').filter({hasText:'Harbour'}).click();await title('Harbour Council')
 assert.ok(await page.evaluate(()=>+document.querySelector('#inst-space').style.zIndex>+document.querySelector('#bio-space').style.zIndex))
 // Tools: comparison with its refusal, office holders, careers, a chain.
 await space.locator('[data-act=i-tool][data-val=compare]').click();await pane.locator('select[name=i0]').selectOption('sample-council');await pane.locator('select[name=i1]').selectOption('sample-guild');await pane.locator('.in-form .primary').click()
 await pane.locator('.bio-compare').waitFor();assert.match(await pane.innerText(),/There is no total/)
 await space.locator('[data-act=i-tool][data-val=holders]').click();await pane.locator('[name=year]').fill('1305');await pane.locator('.in-form .primary').click();await title('1305');assert.match(await pane.innerText(),/Mira[\s\S]*Oren/)
 await space.locator('[data-act=i-tool][data-val=moved]').click();await title('People who served');assert.match(await pane.innerText(),/Oren of Borea/)
 await space.locator('[data-act=i-tool][data-val=path]').click();await pane.locator('select[name=a]').selectOption('sample-council');await pane.locator('select[name=b]').selectOption('sample-guild');await pane.locator('.in-form .primary').click();await pane.locator('.in-chain').waitFor()
 // Narrow and keyboard.
 await page.setViewportSize({width:390,height:844});await page.goto(url+'#inst=sample-council');await title('Harbour Council');await tab('structure');await pane.locator('.in-box').first().waitFor()
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0)
 await page.setViewportSize({width:1500,height:1000});await page.keyboard.press('Escape');await page.keyboard.press('Escape');assert.equal(await space.isVisible(),false)
 // In a Study, and kept there.
 await page.locator('aside [data-act=study]').filter({hasText:'Power check'}).click();const w=page.locator('[data-in]')
 for(const [i,s] of [[0,'.in-box'],[1,'.bio-compare'],[2,'.in-person'],[3,'.in-node'],[4,'.in-map']]){await w.nth(i).scrollIntoViewIfNeeded();await w.nth(i).locator(s).first().waitFor()}
 await w.nth(0).locator('[data-act=i-open]').first().click();await title('Harbour Council');assert.match(await hash(),/@1300/)
 await tab('network');await space.locator('[data-act=i-pin]').click();await page.waitForFunction(()=>document.querySelectorAll('[data-in]').length===6)
 assert.deepEqual(errors,[])
 console.log('Entry, offices, one moment, powers, time, places, amounts, texts, relations, people, tools and Studies passed')
}
run().catch(async e=>{console.error(e);process.exitCode=1;const p=browser?.contexts()[0]?.pages()[0];if(p){console.error('Message shown:',await p.locator('#toast').innerText().catch(()=>''));if(process.env.VOX_SHOT)await p.screenshot({path:process.env.VOX_SHOT}).catch(()=>{})}}).finally(async()=>{await browser?.close();for(const c of [child,apps])if(c&&c.exitCode===null&&c.signalCode===null){c.kill();await once(c,'exit')}fs.rmSync(home,{recursive:true,force:true});process.exit()})
