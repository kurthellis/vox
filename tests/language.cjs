// The owner's Language and Culture workflow, end to end, in an isolated Chrome profile, workspace and invented records.
// Set VOX_PLAYWRIGHT to a playwright-core module path.
const path = require("node:path"), fs = require("node:fs"), {spawn, execFileSync} = require("node:child_process"), {once} = require("node:events")
const readline = require("node:readline"), assert = require("node:assert/strict")
const {chromium} = require(process.env.VOX_PLAYWRIGHT || "../.local/node_modules/playwright-core")
const dir = path.resolve(__dirname, ".."), target = path.join(dir, ".local", "evidence")
fs.mkdirSync(target, {recursive: true})
const home = fs.mkdtempSync(path.join(dir, ".local", "language-")), library = path.join(home, "library")
fs.mkdirSync(library)
const env = {...process.env, ESL_GEOGRAPHY: library, PYTHONUTF8: "1"}
// The shop letters, the written records and one invented person who is linked to an expression.
execFileSync("python", ["-c", `
import sys
from pathlib import Path
from tests.test_geo import library, package as people
from tests.test_language import package, snapshot
from vox import geo, knowledge, language, pulse, store
geo.LIB = library(Path(sys.argv[1]))
home = Path(sys.argv[2])
store.initialize(home)
db = store.connect(home)
with db:
    pulse.ingest(db, snapshot())
    knowledge.write(db, "kb-import", people())
who = db.execute("SELECT id FROM entity WHERE name='Ana Test'").fetchone()[0]
pack = package("n7")
pack["essays"]["first"]["body"] += "\\n\\n[[bio:" + who + "|Ana Test]] wrote back."
pack["essays"]["first"]["people"] = [who]
with db:
    print(language.write(db, "lang-import", {**pack, "apply": True}))
db.close()
geo.LIB.close()
`, library, path.join(home, "vox")], {cwd: dir, env, stdio: ["ignore", "inherit", "inherit"]})
let child, browser, page, url
const errors = []
const act = (a, v) => '[data-act="' + a + '"]' + (v === undefined ? "" : '[data-val="' + v + '"]')
const L = "#lang-space "
const has = async (s, re) => {for(const end = Date.now() + 15000; ; await page.waitForTimeout(60)){const t = await page.locator(s).first().innerText().catch(() => ""); if(re.test(t))return; if(Date.now() > end)throw new Error(s + " never showed " + re + "\n" + t.slice(0, 600))}}
;(async () => {
 child = spawn("python", ["-m", "vox", "--home", path.join(home, "vox"), "serve", "--port", "0"], {cwd: dir, env, windowsHide: true, stdio: ["ignore", "pipe", "inherit"]})
 url = (await once(readline.createInterface({input: child.stdout}), "line"))[0]
 browser = await chromium.launch({channel: "chrome", headless: true, args: ["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"]})
 page = await browser.newPage({viewport: {width: 1440, height: 900}})
 page.setDefaultTimeout(9000)
 page.on("pageerror", err => {errors.push(err.message); console.log(err.message)})
 await page.goto(url)
 // A panel in a Study follows the selected place and says when nothing is recorded there.
 await page.click("aside " + act("study", "macro")); await page.waitForSelector(".grid")
 await page.click(act("addwidget")); await page.click('.chooser [data-val="language"]')
 await page.locator("[data-lang]").first().scrollIntoViewIfNeeded()
 await page.locator("[data-lang] " + act("l-pick")).filter({hasText: "Borea"}).click(); await has("[data-lang]", /過労死/)
 await page.locator("[data-lang] " + act("l-pick")).filter({hasText: "Alvia"}).click().catch(async () => page.evaluate(() => import("/instruments.js").then(m => m.bus.emit({type: "region", value: "iso:AAA", label: "Alvia"}))))
 await has("[data-lang]", /The rent letter/)
 // The essay: figure, checked quotation, source note.
 await page.locator("[data-lang] " + act("l-essay", "first")).first().click()
 await page.waitForSelector(L + ".lg-essay .lg-fig svg"); await has(L + ".lg-voice", /過労死をなくしてください[\s\S]*Please end it/)
 await page.click(L + act("l-cite", "stat")); assert.ok(await page.locator(L + ".lg-notes[open] li.on").isVisible())
 // Pointing at the original wording finds the researched expression.
 await page.click(L + ".lg-voice " + act("l-piece", "shop|n7")); await has("dialog", /休みが必要です/)
 await page.keyboard.press("Escape"); await page.waitForFunction(() => !document.querySelector("dialog").open)
 assert.ok(await page.locator("#lang-space").isVisible())
 // Indicator with its definition and table.
 await page.click(L + ".lg-essay " + act("l-measure", "rentline")); await page.waitForSelector(L + ".lg-one svg")
 await page.locator(L + ".lg-one .lg-more summary").click(); await has(L + ".lg-one .lg-table", /2021\s+104\.5/)
 // Comparison: a theme leads to its passages.
 await page.click(L + act("l-tab", "compare")); await page.waitForSelector(L + ".lg-themes")
 await page.locator(L + ".lg-themes " + act("l-concept")).first().click(); await page.waitForSelector("dialog[open] .lg-pass mark")
 await has("dialog", /\d of \d+ texts/)
 await page.keyboard.press("Escape")
 // Expression, its evidence, and the map. Only the topmost layer closes.
 await page.click(L + act("l-tab", "lexicon")); await page.click(L + act("l-lexeme", "karoshi")); await has(L + ".lg-entry", /Invented entry[\s\S]*1 of 10|1 of 2/)
 await page.click(L + act("l-save", "karoshi")); await has(L + act("l-save", "karoshi"), /In my lexicon/)
 await page.locator(L + ".lg-entry " + act("l-map")).first().click(); await page.waitForSelector("#carto-space canvas"); await has(".ct-right", /Borea[\s\S]*Language and culture/)
 await page.keyboard.press("Escape"); await page.waitForSelector("#carto-space", {state: "hidden"}); assert.ok(await page.locator("#lang-space").isVisible())
 // A person in the essay, and the way back from the dossier.
 await page.goto(url + "#lang=essay:first"); await page.reload(); await page.click(L + act("l-bio")); await has("#bio-space .bio-pane", /Ana Test[\s\S]*Language and culture/)
 await page.locator("#bio-space " + act("l-about")).click(); await has(L + ".lg-pane", /The rent letter/)
 // Into the Study, and still there after a reload.
 await page.click(L + act("l-close")); await page.waitForSelector("#lang-space", {state: "hidden"})
 if(await page.locator("#bio-space").isVisible())await page.keyboard.press("Escape")
 await page.click("aside " + act("study", "macro")); await page.waitForSelector("[data-lang]")
 await page.locator("[data-lang]").first().scrollIntoViewIfNeeded()
 await page.locator("[data-lang] " + act("l-pick")).filter({hasText: "Alvia"}).click()
 await page.locator("[data-lang] " + act("l-essay", "first")).first().click(); await page.locator(L + act("l-pin", "essay|first")).click()
 await page.waitForFunction(() => document.querySelectorAll("[data-lang]").length === 2)
 await page.click(L + act("l-close"))
 await page.reload(); await page.click("aside " + act("study", "macro")); await page.waitForSelector("[data-lang]"); await page.locator("[data-lang]").last().scrollIntoViewIfNeeded(); await page.waitForFunction(() => document.querySelectorAll("[data-lang] .lg-essay").length === 1)
 await page.screenshot({path: path.join(target, "language-study.png")})
 assert.deepEqual(errors, [])
 console.log("Language and Culture workflow passed")
})().catch(err => {console.error(err); process.exitCode = 1; return page?.screenshot({path: path.join(target, "language-failure.png")})}).finally(async () => {await browser?.close(); child?.kill(); if(child && child.exitCode === null)await once(child, "exit").catch(() => {}); fs.rmSync(home, {recursive: true, force: true, maxRetries: 5, retryDelay: 200})})
