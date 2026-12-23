// Measures Language and Culture on this computer with a copy of a real library. Give a copy: opening a Study is recorded in it.
//   node tests/language_benchmark.cjs <vox home> [output.json] [study name to open as well]
// Medians of three new browser pages in headless Chrome with the hardware renderer. Set VOX_PLAYWRIGHT.
const path = require("node:path"), fs = require("node:fs"), {spawn, execFileSync} = require("node:child_process"), {once} = require("node:events"), readline = require("node:readline")
const {chromium} = require(process.env.VOX_PLAYWRIGHT || "../.local/node_modules/playwright-core")
const dir = process.env.VOX_CODE || path.resolve(__dirname, ".."), home = path.resolve(process.argv[2]), out = process.argv[3], other = process.argv[4]
const all = {}, r = {}, median = a => [...a].sort((x, y) => x - y)[a.length >> 1]
;(async () => {
 let t = performance.now()
 const child = spawn("python", ["-X", "utf8", "-m", "vox", "--home", home, "serve", "--port", "0"], {cwd: dir, windowsHide: true, stdio: ["ignore", "pipe", "inherit"]})
 const url = (await once(readline.createInterface({input: child.stdout}), "line"))[0]
 r.server_start_ms = Math.round(performance.now() - t)
 const browser = await chromium.launch({channel: "chrome", headless: true, args: ["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"]})
 const errors = []
 try{
  for(let run = 0; run < 3; run++){
   const page = await browser.newPage({viewport: {width: 1440, height: 900}}); page.setDefaultTimeout(20000)
   page.on("pageerror", e => errors.push(e.message))
   const timed = async (name, fn) => {const t = performance.now(); await fn(); await page.evaluate(() => new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(ok)))); (all[name] ??= []).push(Math.round(performance.now() - t)); await page.waitForTimeout(400)}
   const L = "#lang-space ", act = (a, v) => `[data-act="${a}"]` + (v === undefined ? "" : `[data-val="${v}"]`)
   await timed("app_open", async () => {await page.goto(url); await page.waitForSelector('aside [data-act="study"]')})
   if(other)await timed("other_study", async () => {await page.click(`aside [data-act="study"]:has-text("${other}")`); await page.waitForSelector(".grid .widget canvas,.grid .widget")})
   if(!await page.locator('aside [data-val="language"]').count()){await page.close(); continue}
   for(const name of ["Work, Housing", "How Societies", "Economic Anxiety", "Cultural Voices"])
    if(await page.locator(`aside [data-act="study"]:has-text("${name}")`).count())await timed("study " + name, async () => {await page.click(`aside [data-act="study"]:has-text("${name}")`); await page.waitForSelector("[data-lang]>:not(.bio-wait)")})
   await timed("workspace", async () => {await page.click('aside [data-val="language"]'); await page.waitForSelector(L + ".lg-row")})
   await timed("one_country", async () => {const old = await page.locator(L + ".lg-pane").innerText(); await page.locator(L + act("l-place")).nth(2).click(); await page.waitForFunction(o => document.querySelector("#lang-space .lg-pane").innerText !== o, old, {polling: "raf"}).catch(() => {})})
   await page.locator(L + act("l-place")).first().click(); await page.waitForTimeout(300)
   await timed("essay", async () => {await page.locator(L + ".lg-row").first().click(); await page.waitForSelector(L + ".lg-essay")})
   await timed("lexicon", async () => {await page.click(L + act("l-tab", "lexicon")); await page.waitForSelector(L + ".lg-card")})
   await timed("lexicon_search", async () => {await page.fill("#lang-q", "overwork"); await page.waitForFunction(() => {const n = document.querySelectorAll("#lang-space .lg-card").length; return n && n < 40}, null, {polling: "raf"})})
   await timed("entry", async () => {await page.locator(L + ".lg-card").first().click(); await page.waitForSelector(L + ".lg-entry")})
   await page.fill("#lang-q", ""); await page.waitForTimeout(400)
   await timed("comparison", async () => {await page.click(L + act("l-tab", "compare")); await page.waitForSelector(L + ".lg-themes")})
   await timed("passages", async () => {await page.locator(L + ".lg-themes " + act("l-concept")).first().click(); await page.waitForSelector("dialog[open] .lg-pass")})
   await page.close()
  }
  for(const k in all)r[k] = {median_ms: median(all[k]), first_ms: all[k][0], all: all[k]}
  r.page_errors = errors
  try{r.server_memory_mb = Math.round(+execFileSync("powershell.exe", ["-NoProfile", "-Command", `((Get-CimInstance Win32_Process | Where-Object {$_.ProcessId -eq ${child.pid} -or $_.ParentProcessId -eq ${child.pid}}) | Measure-Object WorkingSetSize -Sum).Sum/1MB`]).toString())}catch{}
 }catch(err){r.failed = err.message; console.error(err)}
 finally{await browser.close(); child.kill()}
 const text = JSON.stringify(r); console.log(text); if(out)fs.writeFileSync(out, text)
})()
