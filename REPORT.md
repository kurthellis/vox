# Vox · VOX-003 Intellectual Mapping

**19 December 2026 · main · Vox 1.3.0 · SQLite schema 4**

Start from a passage or open **Maps** in a Study. Compare explanations side by side, inspect the evidence behind each link, and record an assumption, test and relevant variables. A name opens the contributor's documented claims and issue history. **Export selection** carries the evidence and definition versions into a separate investigation. The working notebook stays local.

OpenAI Codex (GPT-6) implemented the application changes, migrations, tests and documentation on top of `baa5925e6386f82abd84a1100fb62df4408bb608`. The owner’s separate publication receipt records the exact resulting commit, remote verification time and Omni launch identity. No subagents or paid inference services were used for this upgrade. The research workspace and editorial readings are excluded from the public repository.

## Verification for this release

* `python -m unittest discover -s tests -v` passed 17 tests on Python 3.12.10 with SQLite 3.49.1. Coverage includes a populated version 3 migration and backup, version 1 upgrade, attribution, search, duplicate control, role intersections, excluded endpoints, corrections, same-identity update rules, conditional readings, custom dimensions, optimistic revisions and persistent snapshots.
* `node tests/browser.cjs` uses a disposable workspace and a separate headless Chrome profile. Set `VOX_PLAYWRIGHT` to the local Playwright Core module if it is outside the ignored dependency folder. The workflow exercises the original import and review tools, composing a map from a passage, competing interpretations, custom fields, contributor comparison, filtering, export privacy, saved revisions, dark mode, phone layout and restart.
* Live checks are separate from these fixtures. The local verification compares prior rows and widget order with the automatic backup, checks quote offsets and foreign keys, and exercises the maps against the persistent collection. Warm operation timings describe that installation only. A new installation starts from the public sample.
* [Mapping guide](docs/MAPPING.md) · [Source extraction](docs/AGENTS.md) · [Data dictionary](docs/DATA.md)

## Scope and recovery

The map records interpretations. Matching tags or a repeated position cannot establish an independent source, a causal mechanism or the correctness of a prediction. A publication day is required for a dated change. Consultation of full originals remains important when excerpts are short. The portable selection includes the chosen source language, public attribution and explanatory prose. Review it before sharing.

Keep the migration backup. Use the recovery steps in [README](README.md) with compatible code if required. Reverting a Study arrangement leaves its independent maps and source records in place. An older application should use a matching older backup. No remote sync, external execution service or Econoland dependency is required. This release did not test other browser engines, multi-user stress or an external analysis pipeline.

---

# Historical release · VOX-001

The first release turns a transcript into a searchable Study. Open an idea to read its evidence, compare documented positions and follow their changes over time. A manual review can correct the record while keeping the original reading.

Codex (GPT-6) · 18 December 2026 Eastern · main · base 709310de54041328ecd8bc9c06f078f7d8e9c92c. The release commit containing this report identifies the exact revision. Its Git timestamp records the commit. The separate workstation receipt records remote verification and the outcome of Omni publication and launch. No human review is claimed.

## What was exercised

| Check | Observed result |
| --- | --- |
| Clean load | Three Studies, 16 sources, 31 statements, 18 recorded issue points, 16 issue definitions, 232 approved tags, four manual feeds |
| Python 3.12.10, SQLite 3.49.1 | 11/11 passing via `python -m unittest discover -s tests -v` |
| Chrome browser | New Study, package preview and import, evidence passage, position review, history, resized notes, new widget, rearrangement, dark mode, page close, full server restart, search and persisted edits passed |
| Additional Chrome checks | Topic alias, plain pasted text, speaker confirmation, manual statement, markup displayed as text, 390-pixel viewport with no document overflow |
| Recovery | Populated SQLite backup and restore, retained rollback copy, v1 to v3 migration, stale Study edit rejection, historical Study restoration |
| Live feeds | One explicit read per endpoint yielded 44 Bank of Japan, 15 Federal Reserve, 40 NIST and 50 GAO items. These are counts at test time. Japan's trade ministry declined HTTP access. Its feed was excluded. Offline RSS and Atom fixtures exercise malformed input and last-good preservation. |
| Visuals | Seven credited JPEGs cached outside Git. Offline inventory without files returns null retrieval times. Chrome displayed real images and initials. No invented likenesses. |

[Desktop Study](docs/screens/study.png) · [Phone](docs/screens/phone.png) · [Drill-down](docs/screens/evidence.png) · [Preview](docs/screens/preview.png) · [Imported evidence](docs/screens/imported.png) · [Positions](docs/screens/positions.png) · [Dark workspace](docs/screens/dark.png)

The screenshots came from automated Chrome in a disposable workspace. They document browser behavior. The independent Omni test requires an actual matching asset, readiness checks and a verified runtime identity. Owner judgment is separate.

The ordinary interface imported [Powell's 2024 speech](https://www.federalreserve.gov/newsevents/speech/powell20240823a.htm) using [this package](sample/turn.json). Two linked statements produce five distinct tags across the pair. One point on maintaining restrictive policy for longer carries a qualified negative reading, marked candidate. The source identifies cuts as the direction and leaves timing open. The test reviewed the point and verified that the earlier reading remained inspectable.

## Evidence and evaluation

The starter reader contains short attributed passages. No user transcript or separately cached original media ships in Git. [The source manifest](sample/reader.json) gives links, publication precision, excerpt scope and the editorial interpretations. [Visual credits](sample/credits.json) identify NASA imagery and public-domain official portraits. Satellite imagery illustrates the subject and is not an image of the cited event. Public access alone does not grant redistribution rights.

The reading selection favors US public institutions. Its disagreement cases include [Obama’s Oregon speech](https://obamawhitehouse.archives.gov/the-press-office/2015/05/08/remarks-president-trade/) and [Trump’s TPP withdrawal](https://trumpwhitehouse.archives.gov/presidential-actions/presidential-memorandum-regarding-withdrawal-united-states-trans-pacific-partnership-negotiations-agreement/). Withdrawal is classified only on the specific agreement. Incidental insights include the lease turnover lag in [Powell’s 2023 remarks](https://www.federalreserve.gov/newsevents/speech/powell20230825a.htm), an example of irregular heartbeat detection in a [GAO podcast](https://www.gao.gov/assets/880/873859.txt) and leaf counts as an input to irrigation decisions in [NASA’s Landsat documentary](https://svs.gsfc.nasa.gov/11097).

The fictional test speaker first mentions a train and then endorses more public financing for health care. The unrelated passage produced zero points and the funding utterance produced exactly one. In a separate authored table, ten supplied examples retained ten expected statuses and their scores. Three were numerical, including explicit neutrality. Seven stayed unscored. Two additional raw lines, generic praise and an unrelated remark, produced zero issue points. There were zero extra or missing points against these fixture labels. This is a check of preservation and adjudication, not evidence of automated classification quality. The author supplied the labels. No independent human gold set or semantic recall estimate is available. Text-only ingestion intentionally omits all stances, even explicit ones, until a person or agent annotates them. Review any assertion against the source before reuse.

## Reproduce the measurements

```powershell
python -m tests.load
npm install --prefix .local --ignore-scripts --no-audit --no-fund playwright-core@1.55.0
node tests/browser.cjs
```

The optional browser test uses an existing Chrome and creates disposable data and screen captures under ignored .local. Set VOX_BROWSER to msedge to exercise Edge. No application build or model call is required. The timed test reused the workstation's Node 26.14.0 and Chrome. Wall time for the final Chrome run's first navigation through visible headline was 2,058 ms and reload was 1,335 ms. The isolated restart through the listening URL took 5,556 ms. Measurements include machine load and browser test overhead. The restart time is separate from page load.

Synthetic run on 100 sources with 5,000 statements and observations, nine repetitions per query, including materialization and analysis. Indexing took 6.168 seconds. Median text search for 100 hits took 43.62 ms and combined topic, issue and text search took 63.04 ms. A 1,500-row overview took 336.70 ms. The first combined run took 457.99 ms before adding the classification target index. Measured database size was 11,833,344 bytes. Total benchmark process CPU was 9.406 seconds with a peak working set of 39,030,784 bytes. These are local samples, not a throughput guarantee. The benchmark excludes browser rendering.

Elapsed development through pre-publication checks was about 35 minutes. Paid model/API spend was $0. Exact token usage, overall workstation energy, whole-session CPU and internal model build ID were unavailable. No background polling, paid extraction, scraping, cloud service or unrelated installation was used.

## Boundaries and rollback

* Local single-owner workspace, plain SQLite, loopback only. No network authentication. Protect the user account, backups, API and exported files. File inputs are UTF-8. Limit requests to 12 MB. News uses public HTTPS, 2 MB responses and up to 80 usable links. No redirects, private addresses, paywalls or automatic fetches. Links alone supply metadata. No audio or video download.
* Fingerprints catch repeated normalized text with the same speaker sequence. Revised captions, translations and edited syndications need manual review. FTS5 plus topic aliases and hierarchy provide lexical discovery. ASR and automatically parsed speakers require verification. The agent contract verifies local references and exact spans, not the truth of a claim or an external page's authenticity.
* Numeric scores are ordinal. No mean, opinion prediction or general personal rating. [Data limitations and export definitions](docs/DATA.md) include the 1,500-row board page and 50,000-row export bound. Notes support bold and emphasis. Feed and source links are independent of Study layout history.
* For an unwanted edit, use the Study clock or append a correction. For a bad update, stop only Vox through its launcher, retain a `python -m vox backup` copy and restore a compatible snapshot with `python -m vox restore "path"`. Restoring also saves the displaced database. Cache files are optional and separate. For later code regressions use a clean checkout pinned to this release and the corresponding backup. The previous Git base is documentation only. To withdraw this first release, stop Vox and leave its data intact. No working predecessor is implied. Never reset another app or the shared Omni checkout.

## Capability report

The Foundation snapshot generation 1895 exposed Python and Node and had no Vox entry. The 600-token search “Tag and compare source-linked observations in persistent research widgets” returned five results. Focused searches for source-linked and widgets returned none. The Emergo LIFE-DIVERGENCE instrument compares simulated lives and has no native Vox binding. No instrument code was ported. Vox reuses the Omni local application and snapshot contracts. Its reusable output is the observation and summary export described in docs/DATA.md. No cross-project adapter or capability registration is proposed in this first release. A future Econoland reader can join issue and version before combining cells.
