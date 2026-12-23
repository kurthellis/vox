// The owner's Cartography workflow, end to end, in an isolated Chrome profile, workspace and invented library.
// Set VOX_PLAYWRIGHT to a playwright-core module path.
const path = require("node:path"), fs = require("node:fs"), {spawn, execFileSync} = require("node:child_process"), {once} = require("node:events")
const readline = require("node:readline"), assert = require("node:assert/strict")
const {chromium} = require(process.env.VOX_PLAYWRIGHT || "../.local/node_modules/playwright-core")
const dir = path.resolve(__dirname, ".."), target = path.join(dir, ".local", "evidence")
fs.mkdirSync(target, {recursive: true})
const home = fs.mkdtempSync(path.join(dir, ".local", "cartography-")), library = path.join(home, "library")
fs.mkdirSync(library)
const env = {...process.env, ESL_GEOGRAPHY: library, PYTHONUTF8: "1"}
execFileSync("python", ["-c", "import sys,json;from tests.test_geo import library,package;library(sys.argv[1]);open(sys.argv[2],'w',encoding='utf8').write(json.dumps(package()))", library, path.join(home, "package.json")], {cwd: dir, env})
let child, browser, page, url
const errors = []
const start = async () => {child = spawn("python", ["-m", "vox", "--home", path.join(home, "vox"), "serve", "--port", "0"], {cwd: dir, env, windowsHide: true, stdio: ["ignore", "pipe", "inherit"]}); url = (await once(readline.createInterface({input: child.stdout}), "line"))[0]}
const act = (a, v) => '[data-act="' + a + '"]' + (v === undefined ? "" : '[data-val="' + v + '"]')
const text = s => page.locator(s).first().innerText()
const S = f => page.evaluate("(" + f + ")(window.voxCarto.probe())")
// The page forbids evaluated strings inside its own code, so conditions are polled from here.
const until = async f => {for(const end = Date.now() + 15000; ; await page.waitForTimeout(60)){if(await S(f))return; if(Date.now() > end)throw new Error("Timed out: " + f)}}
;(async () => {
 await start()
 browser = await chromium.launch({channel: "chrome", headless: true, args: ["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"]})
 page = await browser.newPage({viewport: {width: 1440, height: 900}})
 page.setDefaultTimeout(15000)
 page.on("pageerror", err => {errors.push(err.message); console.log(err.message)})
 await page.goto(url)
 await page.waitForSelector("aside " + act("study", "macro"))
 await page.evaluate(async body => {const r = await fetch("/api/toolbot", {method: "POST", headers: {"Content-Type": "application/json"}, body}); if(!r.ok)throw new Error(await r.text())}, JSON.stringify({tool: "kb-import", input: JSON.parse(fs.readFileSync(path.join(home, "package.json"), "utf8"))}))
 // Workspace, search, dossier.
 await page.click("aside " + act("view", "cartography")); await page.waitForSelector("#carto-space canvas")
 await until("({S})=>S.maps[0]?.data.assoc?.placed>=2")
 await page.fill("#ct-q", "kest"); await page.click(".ct-suggest button >> nth=0")
 await until("({S})=>S.region?.place?.id==='gn:1'")
 assert.match(await text(".ct-pane"), /Ana Test/)
 // Biography opens above the map and returns to it. Only the topmost layer closes.
 await page.click(".ct-pane " + act("c-person")); await page.waitForSelector("#bio-space:not([hidden])")
 assert.match(await page.locator("#bio-space .bio-pane").innerText(), /Ana Test/)
 await page.keyboard.press("Escape"); await page.waitForSelector("#bio-space", {state: "hidden"})
 assert.ok(await page.locator("#carto-space").isVisible())
 // Compare two countries.
 for(const id of ["iso:AAA", "iso:BBB"]){
  await page.evaluate(id => window.voxCarto.act("c-dossier", id), id); await until(`({S})=>S.region?.place?.id==='${id}'`)
  await page.click(".ct-actions " + act("c-compare", id))
 }
 await page.waitForSelector(".ct-compare"); assert.match(await text(".ct-compare"), /Alvia[\s\S]*Borea/)
 // An area holds only records with a town-level place.
 await page.evaluate(() => {const {S} = window.voxCarto.probe(); S.docs[0].area = "5 5,15 5,15 15,5 15"; S.right = "area"; return window.voxCarto.act("c-tab", "overview")})
 await page.waitForFunction(() => /Ana Test/.test(document.querySelector(".ct-right").innerText)); assert.doesNotMatch(await text(".ct-right"), /Bo Test/)
 await page.click(".ct-right " + act("c-unarea"))
 // Save, close, reopen: the same map returns.
 await page.click(".ct-bar " + act("c-save")); await page.fill("dialog [name=name]", "Two countries"); await page.click("dialog button.primary")
 await page.waitForFunction(() => !document.querySelector("dialog").open)
 const saved = await S("({S})=>JSON.stringify([S.docs[0].compare,S.docs[0].view.zoom])")
 await page.reload(); await page.click("aside " + act("view", "cartography")); await page.waitForSelector("#carto-space canvas")
 await page.click(".ct-tools " + act("c-panel", "saved")); await page.click(".ct-left " + act("c-load")); await until("({S})=>S.saved?.name==='Two countries'&&S.maps[0]")
 assert.equal(await S("({S})=>JSON.stringify([S.docs[0].compare,S.docs[0].view.zoom])"), saved)
 // Into a Study, and a selection there filters Quant.
 await page.click(".ct-bar " + act("c-close")); await page.click("aside " + act("study", "macro")); await page.waitForSelector(".grid")
 await page.click(act("addwidget")); await page.click(".chooser " + act("addtype", "quant")).catch(async () => page.click('.chooser [data-val="quant"]'))
 await page.waitForSelector("[data-quant] .bio-denominator")
 await page.click(act("addwidget")); await page.click('.chooser [data-val="cartography"]')
 await page.locator("[data-carto]").scrollIntoViewIfNeeded(); await page.waitForSelector("[data-carto] canvas")
 const before = await text("[data-quant] .bio-denominator")
 await page.evaluate(() => import("/instruments.js").then(m => m.bus.emit({type: "region", value: "iso:AA-N", label: "North Province"})))
 await page.waitForFunction(b => {const n = document.querySelector("[data-quant] .bio-denominator"); return n && n.innerText !== b}, before)
 assert.match(await text("[data-quant]"), /North Province/); assert.match(await text("[data-quant] .bio-denominator"), /^1 records? selected/)
 await page.screenshot({path: path.join(target, "cartography-study.png")})
 // Opening the workspace from the widget keeps its map; no more than one map engine stays alive.
 await page.click("[data-carto] " + act("c-open")); await page.waitForSelector("#carto-space canvas")
 assert.equal(await S("({S,live})=>S.maps.length+live.size"), 1)
 await page.click(".ct-bar " + act("c-close"))
 await until("({S})=>S.maps.length===0")
 assert.deepEqual(errors, [])
 console.log("Cartography workflow passed")
})().catch(err => {console.error(err); process.exitCode = 1; return page?.screenshot({path: path.join(target, "cartography-failure.png")})}).finally(async () => {await browser?.close(); child?.kill(); if(child && child.exitCode === null)await once(child, "exit").catch(() => {}); fs.rmSync(home, {recursive: true, force: true, maxRetries: 5, retryDelay: 200})})
