# VOX-013 · People and institutions

The regional reading ribbon now opens a searchable directory. An institution connects people through dated relationships with evidence links. Publications point to the original library records. See [the curator guide](docs/VOICES.md).

This release integrates Vault navigation and per-region economic selection. Regional Intelligence Journal v1 ships as a reusable layout. The public application contains no owner directory, private Study snapshot or local media. Database schema 7 is unchanged. Older regional packs work without directory data.

## Previous release

# Vox · VOX-011 Intelligence Journal

Vox 1.11.0 · based on a8be78a9fe053a6995d2cf3423966741a1d1e825. [Reading and agent guide](docs/JOURNAL.md) · [preview package](sample/journal.json).

One continuous page groups reporting and companion instruments by editorial section. Stable passage selections limit narrative repetition while analytical instruments keep their evidence. ToolBot can preview and apply a layout with revision checks. Prior revisions remain in Study history. Personal research, profiles, images, timings and screenshots remain local.

52 tests passed. Desktop and narrow Chrome checks covered the three regional Studies, matrix filtering and reset, compact expansion, map branches, credits and contributor profiles. Single-run timings for opening and profiles increased despite the shorter flagship page. The tests used local Windows resources and no paid API calls or monitoring.

## VOX-010 Country economy and floating definitions

Vox 1.10.0 · SQLite schema unchanged · based on 06e0907bc11ccd9e467ce0b5bf7147e983262411. [Owner guide and data contract](docs/COUNTRY.md).

The country widget reads dated offline observations and links to existing evidence. The browser keeps five recent map branches per mounted map and 128 lookup results per page. Annual and exchange controls save a Study revision and repaint the affected chart. Dictionary matches use the existing indexed gloss table. The owner installation contains the selected country data, research, licensed readings, benchmarks, screenshots and handoff. They are excluded from source control.

51 unit tests passed on Windows. The local Chrome checks used an isolated copy of the owner workspace, with 1500 and 390 pixel views. Map scripting improved on repeated branches. Wall time varied widely and includes automation and frame scheduling. Cold opening was slightly slower in the final run. No monitoring, paid inference or external application edits.

## VOX-009 Regional Intelligence Desk

Vox 1.9.0 · SQLite schema 7 · 20 December 2026 Eastern. [Owner guide and design decisions](docs/REGIONAL.md). Built from 8de6656f7ba5770694321e7f4ec4960fc9c8a2ee. For the exact public revision run git log -1 --format="%H" --grep="VOX-009: Regional Intelligence Desk". The installation receipt is local.

Five desk templates add source-linked comparisons, photographic dispatches, geographic drill-down, professional context, language notes, expression saves and annual and daily snapshot controls. All instance data remain local. The three populated investigations, third-party imagery, dictionary resources, screenshots, measurements and audit tables are excluded from Git. No automated acquisition, paid translation or continuous monitoring runs.

On Windows with Python 3.12, 48 unit tests passed. Browser checks on separate copies used Chrome at 1440 and 390 CSS pixels, including saved selections, keyboard map selection, profiles, term saving, the linked bilingual Pulse case and dark theme. A test initially scrolled an element that had been replaced after saving. The rerun waited for rendering and selected the new node. The original three-run measurements are retained separately. Browser times include automation, layout and host contention. No human timing or independent bilingual panel is claimed.

Economic data are historical snapshots. The [World Bank indicators](https://data.worldbank.org/indicator/NV.IND.MANF.ZS) and [Frankfurter reference data](https://frankfurter.dev/) supply measures absent from the installed warehouse. Timing, units, source pages and gaps are disclosed with each delivery. Personal evidence is separate from application publication.

OpenAI Codex (GPT-6), single agent. Local workstation compute included Python, DuckDB, Pillow and headless Chrome. No rented jobs, paid APIs or model benchmarks. Unknown telemetry is recorded as null in the local receipt.

## VOX-008 The Intelligence Atlas

**VOX-008 · The Intelligence Atlas** adds four editable Study templates, attributed statements, offline geographic context and reading controls. See the [owner guide](docs/ATLAS.md) and [design and verification report](docs/ATLAS-REPORT.md). Vox 1.8.0 uses SQLite schema 7. Private examples stay in the owner's workspace.

## VOX-007 · Listening Posts · 20 December 2026

Vox 1.7.0 continues on schema 7. The [methods and results](docs/LISTENING.md) cover the sampling comparison, translation review and acquisition limits. The public release contains the reader, source checks, tests and bounded collection code. Investigation files remain local.

## Previous release

**20 December 2026 · main · Vox 1.6.0 · SQLite schema 7**

Open **Public Pulse** for an original-language word cloud, then select any term. Consult the [owner guide and methods](docs/PULSE.md), [community register](docs/SOURCES-PULSE.md) and [Toolbot contract](docs/PULSE-TOOLS.md). The [synthetic workshop](sample/pulse.json) is safe for testing. Attributed community texts, dictionary data, sounds, private research, local screenshots and workspace copies stay outside the public repository.

## Delivered

* Thirty-seven reviewed source records distinguish eleven routes used in a one-off pilot from twenty-six discovery leads. Automated collection, account access and scheduled monitoring are absent. Import requires a declared reuse basis. The professional-role vocabulary does not apply to ordinary commenters.
* The pilot covers 955 COVID-related comments from five Stack Exchange communities, 359 city-tag assignments, 323 historical Chinese excerpts, 159 editorial exchanges and two formulations of one Hong Kong remark. These 1,798 records include repeated sources and revisions. They do not represent 1,798 independent opinions.
* Four reproducible views share term identifiers. Original lexical counts, document comparisons and changes come from the stored token index. Model themes have exact anchors and show the number of cited passages. The theme labels and coverage are provisional.
* Public Pulse is integrated with Study history, evidence, Newsroom, map citations, research notebooks, the Observatory and personal JSON exchange. Measurement exports preserve the draw. A local dictionary builder and reader interfaces need no paid services. Schema 7 adds seven tables with automatic upgrade backup. Pilot material is installed separately in a new Study.

## Checks and costs

On Windows, all 36 tests passed with `python -m unittest discover`. The suite covers the earlier system plus Unicode spans, original-language counts, score ordering, duplicate handling, smoothed comparisons, identity preservation, anchored readings, cache reuse, provider routing, provenance guards, role dates, lexicon exchange, offline dictionary lookup and migration recovery. `node tests/pulse.cjs` uses Chrome and `VOX_PLAYWRIGHT` pointing to an installed playwright-core module. The synthetic browser run passed import-on-first-open, original and English identity, four modes, narrow view, save and adding a Study widget. The private rehearsal additionally covered all five cases, source highlights, ranked sampling, live controls, a playable synthetic word and professional history. Layout tests at 1,440 and 390 pixels found no overlapping term boxes or horizontal page overflow.

| Synthetic records | Parse and store | Cloud median, 3 runs | Navigation to cloud, one run | Redisplay median, 5 runs |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 129 ms | 46 ms | 3,084 ms | 45 ms |
| 1,000 | 745 ms | 558 ms | 1,164 ms | 32 ms |
| 5,000 | 11,067 ms | 4,048 ms | 4,971 ms | 27 ms |

The synthetic volume series repeated two templates with unique suffixes and 40 thread lanes. It displayed 20–22 terms. The first navigation includes a cold page. Subsequent runs reuse the same browser. Redisplay is a local language-label change through layout, without recomputing counts. Large samples still require a full scan. Host load and vocabulary diversity matter. Performance on these templates is not a capacity guarantee.

The one-off network receipts cover 60 Stack Exchange API responses (12.28 s transfer) and 58 Wikimedia responses (41.10 s), plus four resource downloads (7.62 s). These times exclude intentional pauses, research browsing, retries and setup. Final rehearsal tokenization and storage of the 1,798 records took 12.35 s. Loading, validating and caching 18 supplied readings took 78.72 ms on a separate in-memory database. Repeating all 18 returned 18 cache hits in 36.81 ms. These measure offline handling only. Model authoring happened in the coding session and has no isolated inference timing. No paid calls, subscriptions or third-party model charges were incurred for this release.

## Negative results and scope

There is no representative sentiment measure. Selecting popular questions shapes all subsequent draws, even chronological ones. Four city tags on a travel site do not provide four independent samples of residents. Shared URLs are excluded on both sides of city contrasts. Historical pages repeat wording across years. In the editorial sample, the Chinese and English caps filled in the first window. A three-language time comparison is unsupported. Dictionary first senses sometimes treated common forms as names or inflected fragments as unrelated words. Contextual labels were corrected for the leading cases. Other ambiguity remains. In particular, negation checks can mistake a lexicalized negative for a lost logical operator. No independent bilingual panel certified these readings. Coverage and confidence are separate questions.

## Contribution and provenance

OpenAI Codex (GPT-6) carried out the research, implementation, pilot curation, provisional interpretation, tests and release, with no delegated agents. The owner supplied the brief and existing workspace. The base was `324dd34588842f0f1bebf37d2ed6baa31d2461fb`. Reviewed the [separate translation experiment](https://github.com/kurthellis/vox/tree/ddf47fde0b9b76c3b58328872c2bb6b0423314ac/experiments/translation), [shared research roadmap](https://github.com/kurthellis/emergent-society-lab/blob/6fcc9181640debacea88c2a2033698c747732d58/docs/vault/research/I-20261218-commentary-intelligence-atlas.md) and [Gengo architecture](https://github.com/kurthellis/gengo/blob/134284435db4958fa3d6a27f24ffa9b967810d3f/docs/ARCHITECTURE.md). No changes to those projects or the experiment branch. Use `git log -1 --format="%aI %H %an %s"` at this release for its publication commit and contributor. The private delivery record contains installation verification and owner-specific counts.

---

# Vox · VOX-005 The Intelligence Observatory

**19 December 2026 · main · Vox 1.5.0 · SQLite schema 6**

Open **Observatory** in the sidebar or choose **Ask a question** on a passage. Compare competing explanations and missing evidence, save test plans, run available series in the local Econoland workspace, and bring the dated results back to an argument map. **Track prediction** preserves the passage, conditions, horizon and review history. The [owner and operator guide](docs/OBSERVATORY.md) covers the portable workflow.

Econoland remains optional. Vox runs no analysis on startup. Upgrading backs up the existing Vox database. Full quantitative inputs and dated analytical files live in the separate Econoland data home. Owner material stays out of this repository.

## Verification

OpenAI Codex (GPT-6) implemented and tested VOX-005 at the requested high effort on base `1ab2dc35a360d78c0a3ffe839f4d0abf6198e3f7`. The publication commit and contributor are available with `git log -1`. No paid model service, background monitoring or new deployment was introduced.

* 26 Python checks passed with `python -m unittest discover -s tests`. Browser suites in `tests/browser.cjs`, `tests/newsroom.cjs` and `tests/observatory.cjs` passed with Chrome and Playwright Core. The latter exercises citations, plan download, revisions, forecasts, reload and mobile layout.
* Three private round trips checked 20 Study widgets against the saved summaries. The optional adapter uses the existing `econoland.laboratory/1` implementation, RI-ECONO-LABORATORY-001. No Econoland code change. An intermittent Composer static-resource load failure on refresh was observed. Explicit reopen and calculation checks succeeded. A saved return remains readable in Vox.
* On the same database copy, Chrome viewport and visible-lead criterion, one navigation plus four reloads moved from 607 to 498 ms median. First navigation was 1,966 then 1,857 ms. The old long tail included time before the first API call. The previous single 6.2 s launch was not replicated. The opening snapshot removes a second request wave and avoids loading full Study documents. This small sample is diagnostic, not a latency guarantee.

## Earlier releases

## Vox · VOX-004 The Living Newsroom

**19 December 2026 · main · Vox 1.4.0 · SQLite schema 5**

Open **Newsroom** to inspect new discoveries, compare a source with earlier evidence and build a briefing. Choose **Manual check** to read selected feeds. Open **Sources** to follow, edit or pause them. The first launch migrates an existing database after a backup. The earlier Study boards retain their arrangement and research. [Read the owner guide](docs/NEWSROOM.md).

OpenAI Codex (GPT-6) implemented and tested this revision at the requested high effort on base `a5f72ce27bb3f41fece48ba97c0dc0786b3fe849`. No subagents, model services or recurring jobs were used. The release timestamp, exact published commit and contributor are available from `git log -1 --format="%aI %H %an %s"` at this revision. Owner-specific readings, checks, watchlists, screenshots and the installation receipt are kept outside version control.

## VOX-004 checks and limits

* Twenty-two Python tests cover evidence integrity, migration, immutable map revisions, selected exports, canonical links, possible copies, changed metadata, replay, first extraction against existing text, superseded sources, saved snapshots, filter intersections, recovery and feed cooldowns.
* The desktop and narrow-window Chrome workflow exercises a manual source, an inspection, permitted structured text, Study acceptance, pausing a watchlist, filtering and snapshot reuse through a correction and process restart. The Study and map regression suite uses a separate disposable database.
* The private migration was rehearsed against a copy. The before/after comparison checked original Study documents, notes, collections, map citations, analytical values, evidence, feeds and history. Sample data is independent of these local readings.
* A manual sample of 47 distinct public feed addresses returned usable metadata from 23. Twenty-one were selected for the first reading list. Their median successful download and parse time was 578 ms. The remaining attempts included redirects, permission responses, TLS verification failures, size limits and unusable feed data. No restrictions were bypassed.
* In a populated in-memory copy, 3,000 synthetic discoveries took 8.27 s and grew SQLite’s page allocation by 10,240,000 bytes. An immediate replay suppressed 3,000 of 3,000 in 1.14 s with no added pages. Median times over seven reads were 21 ms for a middle queue page, 20 ms for a relevance page and below 1 ms for a record inspection. Earlier full-list relevance sorting took about 1.6 s. Cached signal flags and an indexed order reduced that cost. These are measurements on one workstation. Watch and Study intersections still filter the eligible records locally. Storage for real texts and snapshots depends on their length.
* Initial inspection in an isolated Chrome profile using the populated workspace took 2.2 s from navigation to the opening lead. Reload took 2.6 s and a queue search took 190 ms. Device load, browser startup and database contents affect these timings.
* No automated model calls are needed for discovery, matching, review, snapshots or export. A structured package can carry many readings in one pass. Model calls for deeper editorial analysis depend on source length and authorized tooling. Token counts, compute use and assistant cost were unavailable.

From the checkout with Python 3.11+ and an optional Playwright Core installation, run the following checks. `VOX_PLAYWRIGHT` may identify an external module path. The benchmark uses synthetic leads in memory.

```text
python -m unittest discover -s tests
python -m tests.desk_benchmark
node tests/browser.cjs
node tests/newsroom.cjs
```

A current database requires the matching application. To roll back, close Vox, preserve a full current backup and use the pre-upgrade backup with its corresponding earlier application. Restoring an older snapshot omits later work. No automated publisher checks or quantitative integration are included.

---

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
