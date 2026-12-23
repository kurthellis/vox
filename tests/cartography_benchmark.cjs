// Measures Cartography on this computer with the real shared library. It writes nothing outside --home.
//   node tests/cartography_benchmark.cjs <vox home> [output.json]
// Every figure is measured in headless Chrome with the hardware renderer. Set VOX_PLAYWRIGHT.
const path = require("node:path"), fs = require("node:fs"), {spawn, execFileSync} = require("node:child_process"), {once} = require("node:events"), readline = require("node:readline")
const {chromium} = require(process.env.VOX_PLAYWRIGHT || "../.local/node_modules/playwright-core")
const dir = path.resolve(__dirname, ".."), home = path.resolve(process.argv[2]), out = process.argv[3]
const r = {}, median = a => [...a].sort((x, y) => x - y)[a.length >> 1]
;(async () => {
 const child = spawn("python", ["-X", "utf8", "-m", "vox", "--home", home, "serve", "--port", "0"], {cwd: dir, env: {...process.env}, windowsHide: true, stdio: ["ignore", "pipe", "inherit"]})
 const url = (await once(readline.createInterface({input: child.stdout}), "line"))[0]
 const browser = await chromium.launch({channel: "chrome", headless: true, args: ["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"]})
 const page = await browser.newPage({viewport: {width: 1440, height: 900}}), cdp = await page.context().newCDPSession(page)
 const net = {n: 0, bytes: 0}, errors = []
 page.on("pageerror", e => errors.push(e.message))
 await cdp.send("Network.enable"); await cdp.send("Performance.enable")
 cdp.on("Network.loadingFinished", e => {net.n++; net.bytes += e.encodedDataLength})
 const heap = async () => {await cdp.send("HeapProfiler.collectGarbage").catch(() => {}); const m = (await cdp.send("Performance.getMetrics")).metrics; return +(m.find(x => x.name === "JSHeapUsedSize").value / 1e6).toFixed(1)}
 // Settled: every map has drawn everything it asked for. Polled inside the page once per frame.
 const settled = () => page.evaluate(() => new Promise(ok => {const t = performance.now(), go = () => {const {S, live} = window.voxCarto.probe(), all = [...S.maps.filter(Boolean), ...[...live.values()].map(x => x.map)]; if(all.length && all.every(m => m.map.loaded() && !m.map.isMoving()) || performance.now() - t > 20000)ok(performance.now() - t); else requestAnimationFrame(go)}; requestAnimationFrame(go)}))
 const timed = async (name, fn) => {const a = {...net}, t = performance.now(); await fn(); const settle = await settled(); r[name] = {ms: Math.round(performance.now() - t), requests: net.n - a.n, kb: Math.round((net.bytes - a.bytes) / 1e3)}; return settle}
 const act = (a, v = "") => page.evaluate(([a, v]) => window.voxCarto.act(a, v), [a, v])
 // Frames while the map pans and zooms for two seconds.
 const frames = name => page.evaluate(() => new Promise(ok => {
  const m = window.voxCarto.probe().S.maps[0].map, list = [], c = m.getCenter(), z = m.getZoom(); let last = performance.now(); const start = last
  m.easeTo({center: [c.lng + 60 / 2 ** z, c.lat], zoom: z + .6, duration: 1000}); setTimeout(() => m.easeTo({center: c, zoom: z, duration: 900}), 1050)
  const go = () => {const n = performance.now(); list.push(n - last); last = n; n - start < 2000 ? requestAnimationFrame(go) : ok(list)}
  requestAnimationFrame(go)
 })).then(l => {const s = [...l].sort((a, b) => a - b); r[name] = {fps: Math.round(1000 * l.length / l.reduce((a, b) => a + b, 0)), median_ms: +median(l).toFixed(1), p95_ms: +s[Math.floor(s.length * .95)].toFixed(1), worst_ms: Math.round(s.at(-1))}})
 try{
  let t = performance.now()
  await page.goto(url); await page.waitForSelector('aside [data-val="cartography"]')
  r.app_open = {ms: Math.round(performance.now() - t), requests: net.n, kb: Math.round(net.bytes / 1e3)}
  r.heap_before_mb = await heap()
  await timed("workspace_cold", async () => {await page.click('aside [data-val="cartography"]'); await page.waitForSelector("#carto-space canvas")})
  await timed("workspace_close_reopen_warm", async () => {await act("c-close"); await act("c-open"); await page.waitForSelector("#carto-space canvas")})
  await frames("pan_world_no_layers")
  await timed("search", async () => {await page.fill("#ct-q", "lusaka"); await page.waitForSelector(".ct-suggest button")})
  await timed("dossier_zambia", async () => act("c-dossier", "iso:ZMB"))
  await timed("indicator_gdp", async () => act("c-shade", "wdi:NY.GDP.PCAP.PP.CD"))
  await timed("tag_filter_on_map", async () => act("c-tagged", "central-banks|Central banks"))
  await act("c-unstat"); await act("c-unfilter")
  // Ohio: one, two and five layers together.
  await page.evaluate(() => {const m = window.voxCarto.probe().S.maps[0].map; m.jumpTo({center: [-83.0, 39.97], zoom: 12.6})}); await settled()
  const add = ["parcels-use", "land-flood", "ohio-wetlands", "ohio-streams", "land-sales"]
  for(const [i, id] of add.entries()){
   await timed("add_layer_" + (i + 1) + "_" + id, async () => {await act("c-add", id)})
   if([1, 2, 5].includes(i + 1)){await frames("pan_" + (i + 1) + "_layers"); await settled()}
  }
  r.heap_five_layers_mb = await heap()
  await timed("hide_a_layer", async () => act("c-eye", "parcels-use"))
  const hidden = {...net}; await page.evaluate(() => window.voxCarto.probe().S.maps[0].map.panBy([500, 0], {duration: 0})); await settled()
  r.requests_for_the_hidden_layer_after_a_pan = await page.evaluate(() => {const m = window.voxCarto.probe().S.maps[0].map; return m.getStyle().layers.some(l => /parcels-use/.test(l.id) && l.layout?.visibility !== "none") ? "still drawn" : 0})
  await timed("show_a_layer", async () => act("c-eye", "parcels-use"))
  // Exact queries over 480,000 parcels.
  const q = body => page.evaluate(async body => {const t = performance.now(), r = await fetch("/api/geo-query", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)}), d = await r.json(); return {ms: Math.round(performance.now() - t), total: d.total}}, body)
  r.filter_acres_and_flood = await q({dataset: "franklin-land", where: [["acres", ">=", 5], ["sfha", "<=", 5]], sum: ["acres"], limit: 40})
  r.filter_repeat = await q({dataset: "franklin-land", where: [["acres", ">=", 5], ["sfha", "<=", 5]], sum: ["acres"], limit: 40})
  r.filter_drawn_area = await q({dataset: "franklin-land", polygon: [[[-83.03, 39.95], [-82.97, 39.95], [-82.97, 40.0], [-83.03, 40.0]]], limit: 40, sum: ["acres"]})
  await act("c-close")
  for(const name of ["Geography of Influence", "The Land Observatory"]){
   const a = {...net}; t = performance.now()
   await page.click(`aside [data-act="study"]:has-text("${name}")`); await page.waitForSelector("[data-carto] canvas"); await settled()
   r["study_" + name.split(" ").at(-1).toLowerCase()] = {ms: Math.round(performance.now() - t), requests: net.n - a.n, kb: Math.round((net.bytes - a.bytes) / 1e3), maps_in_study: await page.locator("[data-carto]").count(), maps_running: await page.evaluate(() => window.voxCarto.probe().live.size)}
  }
  r.heap_study_mb = await heap()
  r.total = {requests: net.n, mb: +(net.bytes / 1e6).toFixed(1)}
  r.page_errors = errors
  r.renderer = await page.evaluate(() => {const g = document.createElement("canvas").getContext("webgl2"), x = g.getExtension("WEBGL_debug_renderer_info"); return g.getParameter(x.UNMASKED_RENDERER_WEBGL)})
  try{r.server_memory_mb = Math.round(+execFileSync("powershell.exe", ["-NoProfile", "-Command", `((Get-CimInstance Win32_Process | Where-Object {$_.ProcessId -eq ${child.pid} -or $_.ParentProcessId -eq ${child.pid}}) | Measure-Object WorkingSetSize -Sum).Sum/1MB`]).toString())}catch{}
 }catch(err){r.failed = err.message; console.error(err)}
 finally{await browser.close(); child.kill()}
 const text = JSON.stringify(r, null, 1); console.log(text); if(out)fs.writeFileSync(out, text)
})()
