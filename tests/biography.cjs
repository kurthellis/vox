// The owner's Biography workflow, end to end, in an isolated Chrome profile and workspace.
// Uses the fictional sample package only. Set VOX_PLAYWRIGHT to a playwright-core module path.
const path = require("node:path")
const fs = require("node:fs")
const {spawn, execFileSync} = require("node:child_process")
const {once} = require("node:events")
const readline = require("node:readline")
const assert = require("node:assert/strict")
const {chromium} = require(process.env.VOX_PLAYWRIGHT || "../.local/node_modules/playwright-core")
const dir = path.resolve(__dirname, "..")
const target = path.join(dir, ".local", "evidence")
fs.mkdirSync(target, {recursive: true})
const home = fs.mkdtempSync(path.join(dir, ".local", "biography-"))
let child, browser, page, url
const errors = [], timings = {}
async function start(){
 child = spawn("python", ["-m", "vox", "--home", home, "serve", "--port", "0"], {cwd: dir, windowsHide: true, stdio: ["ignore", "pipe", "inherit"]})
 url = (await once(readline.createInterface({input: child.stdout}), "line"))[0]
}
async function stop(){
 if(child && child.exitCode === null && child.signalCode === null){child.kill(); await once(child, "exit")}
}
const act = (a, v) => '[data-act="' + a + '"]' + (v === undefined ? "" : '[data-val="' + v + '"]')
const wait = s => page.locator(s).first().waitFor({state: "visible", timeout: 8000})
const click = s => page.locator(s).first().click()
const text = s => page.locator(s).first().innerText()
const shot = name => page.screenshot({path: path.join(target, "biography-" + name + ".png")})
const timed = async (name, fn) => {const t = performance.now(); await fn(); timings[name] = Math.round(performance.now() - t)}
async function open(){
 page = await browser.newPage({viewport: {width: 1440, height: 1000}})
 page.setDefaultTimeout(12000)
 page.on("pageerror", err => {errors.push(err.message); console.log(err.message)})
 page.on("response", r => {if(r.status() >= 400)console.log(r.status(), r.url())})
 await page.goto(url)
 await wait("aside " + act("study", "macro"))
}
async function saveWidget(){
 await click("dialog form button.primary")
 await page.locator("dialog[open]").waitFor({state: "detached", timeout: 8000}).catch(() => {})
 await page.waitForFunction(() => !document.querySelector("dialog").open)
}
(async () => {
 // The fictional package goes through the same preview-then-apply tool an agent would use.
 const pack = JSON.parse(fs.readFileSync(path.join(dir, "sample", "knowledge.json"), "utf8"))
 const input = path.join(home, "package.json")
 fs.writeFileSync(input, JSON.stringify({...pack, apply: true}))
 const report = JSON.parse(execFileSync("python", ["-m", "vox", "--home", home, "toolbot", "kb-import", "@" + input], {cwd: dir, windowsHide: true}).toString())
 assert.equal(report.saved, true)
 await start()
 browser = await chromium.launch({channel: process.env.VOX_BROWSER || "chrome", headless: true})
 try{
  await open()
  // 1 · Open an existing Study.
  await timed("study_open_ms", async () => {await click("aside " + act("study", "macro")); await wait(".grid .widget")})
  const before = await page.locator(".grid .widget").count()
  // 2 · Add a Biography widget from the instrument chooser.
  await click(act("addwidget")); await wait(".chooser.instruments")
  assert.match(await text(".chooser.instruments"), /Biography[\s\S]*Cartography[\s\S]*Newsfeed/i)
  await click(".chooser.instruments " + act("add", "biography")); await wait(".widget.biography")
  assert.equal(await page.locator(".grid .widget").count(), before + 1)
  // 3 · Configure it for a person.
  await click(".widget.biography " + act("editwidget")); await wait("[data-bio-find]")
  await page.fill("[data-bio-find]", "Ada"); await wait(".bio-found " + act("b-choose"))
  await click(".bio-found " + act("b-choose")); assert.match(await text(".bio-chosen"), /Ada Example/i)
  await saveWidget(); await wait(".widget.biography .bio-card")
  assert.match(await text(".widget.biography"), /Ada Example[\s\S]*Governor · Bank of Northland[\s\S]*Why this voice matters/i)
  await shot("compact")
  // Compact to expanded, in place, without leaving the Study.
  await timed("expand_ms", async () => {await click(".widget.biography " + act("b-fold")); await wait(".widget.biography .bio-expanded .bio-claim")})
  assert.match(await text(".widget.biography .bio-expanded"), /Studied at[\s\S]*Harbour University/i)
  await shot("expanded")
  // A group of contributors, a count with its denominator, and a map, all in the same Study.
  for(const [type, fill] of [["biography", async () => {await page.fill('dialog [name="country"]', "Northland")}], ["quant", async () => {}], ["geo", null]]){
   const n = await page.locator(".grid .widget").count()
   await click(act("addwidget")); await click(".chooser:not(.instruments) " + act("add", type))
   await page.waitForFunction(n => document.querySelectorAll(".grid .widget").length > n && !document.querySelector("dialog").open, n)
   if(fill){await page.locator(".widget." + type + " " + act("editwidget")).last().click(); await wait("dialog form"); await fill(); await saveWidget()}
  }
  await wait(".widget.quant .bio-denominator")
  assert.match(await text(".widget.quant .bio-denominator"), /records selected[\s\S]*counted[\s\S]*without this information/i)
  assert.match(await page.locator(".widget.biography").nth(1).innerText(), /2 records[\s\S]*Ada Example[\s\S]*Cy Placeholder/i)
  // 4 · Expand into the full workspace. The Study stays underneath.
  await timed("workspace_ms", async () => {await page.locator(".widget.biography").first().locator(act("instrument")).click(); await wait("#bio-space .bio-top h1")})
  assert.match(await text("#bio-space .bio-top"), /Ada Example/i)
  assert.match(await text("#bio-space .bio-bar"), /Back to Global Macro/i)
  // 6 · Inspect the evidence behind a claim.
  await click("#bio-space " + act("b-tab", "career")); await wait(".bio-time")
  await click(".bio-time details.bio-src summary")
  assert.match(await text(".bio-time details.bio-src"), /Governor's biography[\s\S]*official biography[\s\S]*Born in Port City in 1975/i)
  await click("#bio-space " + act("b-tab", "evidence")); await wait(".bio-legend")
  assert.match(await text(".bio-tabpane"), /documented[\s\S]*interpretation[\s\S]*Governor's biography/i)
  await click("#bio-space " + act("b-tab", "authority"))
  assert.match(await text(".bio-tabpane"), /no combined score[\s\S]*Subject-specific expertise[\s\S]*inflation targeting[\s\S]*Reliability of particular claims[\s\S]*later missed/i)
  await shot("authority")
  // 5 · Follow a relationship and a tag across two countries.
  await click("#bio-space " + act("b-tab", "relations")); await click(act("b-deep")); await wait(".bio-weak")
  assert.match(await text(".bio-weak"), /not evidence of acquaintance[\s\S]*Bo Sample[\s\S]*different periods/i)
  await click('.bio-tabpane .bio-ref:has-text("Harbour University")'); await wait('.bio-top h1:has-text("Harbour University")')
  await click(act("b-members"))
  await page.waitForFunction(() => /3 records/.test(document.querySelector(".bio-dir").innerText))
  assert.match(await text(".bio-dir"), /Northland[\s\S]*Southland[\s\S]*Ada Example[\s\S]*Bo Sample/i)
  await click("#bio-space " + act("b-pane", "tags")); await wait('.bio-pane h1:has-text("Tags across the library")')
  await timed("tag_ms", async () => {await click('.bio-pane ' + act("b-tag", "economists")); await wait('.bio-pane h1:has-text("Economists")')})
  await click('.bio-pane button:has-text("Broader")'); await wait('.bio-pane h1:has-text("Professions and careers")')
  assert.match(await text(".bio-pane"), /in 2 countries[\s\S]*Northland[\s\S]*Southland/i)
  await shot("tag")
  // Compare two records, then add a personal note.
  await click('.bio-pane .bio-row:has-text("Bo Sample")'); await wait('.bio-top h1:has-text("Bo Sample")'); await click(act("b-compare"))
  await page.fill("#bio-q", "Ada Example"); await click('.bio-list .bio-row:has-text("Ada Example")'); await wait('.bio-top h1:has-text("Ada Example")'); await click(act("b-compare"))
  await click("#bio-space " + act("b-pane", "compare")); await wait(".bio-compare")
  assert.match(await text(".bio-compare"), /Bo Sample[\s\S]*Ada Example[\s\S]*Education[\s\S]*never combined/i)
  await shot("compare")
  await click('.bio-compare ' + act("b-open") + ':has-text("Ada Example")'); await wait(".bio-top h1")
  await click("#bio-space " + act("b-tab", "notes")); await page.fill('#bio-space [name="body"]', "Check the appointment decree.")
  await click('#bio-space form button.primary'); await wait('.bio-tabpane .bio-claim:has-text("appointment decree")')
  // 7 · Connect a documented place to the Study's existing map.
  await click("#bio-space " + act("b-tab", "geography")); await wait(".bio-map")
  assert.match(await text(".bio-tabpane"), /Birthplace[\s\S]*Official jurisdiction[\s\S]*no coordinates recorded[\s\S]*Professional location/i)
  await click('.bio-tabpane section:has-text("Birthplace") ' + act("b-tomap"))
  await page.waitForFunction(() => /Shown on the map/.test(document.querySelector("#toast").textContent))
  await click("#bio-space " + act("b-close")); await page.waitForFunction(() => document.querySelector("#bio-space").hidden)
  await wait(".widget.geo .atlas-map")
  assert.match(await text(".widget.geo"), /Ada Example · Birthplace[\s\S]*Biography dossier/i)
  // A branch chosen on the map filters the linked group and count. Clearing it restores them.
  await timed("cross_filter_ms", async () => {
   await click(".widget.geo " + act("a-zoom", "Fictional region")); await click(".widget.geo " + act("a-zoom", "Fictional region>Northland"))
   await wait('.widget.quant .bio-follow:has-text("Northland")'); await wait('.widget.biography .bio-follow:has-text("Northland")')
  })
  assert.match(await page.locator(".widget.biography").nth(1).innerText(), /Following place · Northland[\s\S]*2 records/i)
  assert.match(await text(".widget.quant"), /Following place[\s\S]*Northland/i)
  await shot("linked")
  await click(".widget.quant " + act("b-unfollow"))
  await page.waitForFunction(() => !document.querySelector(".widget .bio-follow"))
  // 8 · Save, restart the server, reopen. Configuration and the map association persist.
  await page.close(); await stop(); await start(); await open()
  await timed("reopen_ms", async () => {await click("aside " + act("study", "macro")); await wait(".widget.biography .bio-card")})
  assert.match(await page.locator(".widget.biography").first().innerText(), /Ada Example/i)
  assert.match(await page.locator(".widget.biography").nth(1).innerText(), /Northland/i)
  assert.match(await text(".widget.geo"), /Ada Example · Birthplace/i)
  assert.equal(await page.locator(".grid .widget").count(), before + 4)
  // Contextual: a speaker name anywhere offers the canonical dossier. The deep link reopens it.
  await page.fill("header .search input", "Powell"); await wait('.who:has-text("Powell")'); await click('.who:has-text("Powell")')
  await wait("dialog " + act("b-open")); await click("dialog " + act("b-open")); await wait('#bio-space .bio-top h1:has-text("Powell")')
  await click("#bio-space " + act("b-tab", "positions")); await wait(".bio-statements .entry")
  assert.match(page.url(), /#bio=ent_/i)
  // Narrow screens stack the directory above the dossier without horizontal overflow.
  await page.setViewportSize({width: 390, height: 844})
  assert.ok(await page.evaluate(() => document.querySelector("#bio-space").scrollWidth <= innerWidth + 1), "narrow overflow")
  await shot("narrow")
  assert.deepEqual(errors, [])
  fs.writeFileSync(path.join(target, "biography.json"), JSON.stringify({passed: true, timings}))
  console.log("biography workflow passed", JSON.stringify(timings))
 }catch(err){
  if(page && !page.isClosed())await shot("failure").catch(() => {})
  throw err
 }finally{
  await browser.close(); await stop()
 }
})().catch(err => {console.error(err); stop().finally(() => process.exit(1))})
