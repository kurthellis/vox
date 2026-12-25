# VOX-019 · The Wealth of Civilizations: A Historical Observatory of Economic Life

Vox 1.19.0 · SQLite schema 12, additive · 25 December 2026 Eastern · built from 56a87e4 (VOX-018). [Historical Economics guide and contract](docs/ECONOMICS.md) · [research record with every source and licence](docs/research/VOX-019.md).

## What changed in the code

* **Historical Economics.** Observations keep the amount and unit of the source, with date, place, scope, method, status, range and limits. Conversions are records too, dated, sourced and marked when disputed. Loaded through `vox.economy/1` (`econ-import`) and shown by one new widget type, `histecon`: coverage, observations, comparison, what a wage bought, thread and conversions.
* **Comparisons that show their work.** Each value is multiplied out from cited records when it is read. Every step can be opened. Units have to cancel or the record is refused. A comparison must say how far its rows can be compared, what kind of claim it supports, what it cannot show and what speaks against it. A row that cannot be made honestly is printed with the reason.
* **Threads.** A subject followed through several journeys. A link between two stops says whether it is documented, inferred or only a parallel.
* **Schema 12** adds tables for observations, conversions, comparisons and threads. Nothing existing is altered.

## Research

| Study | Period | Widgets |
|---|---|---|
| The Price of Rome | 170 BCE–350 | 49 |
| The First Commercial Revolution | 960–1300 | 48 |
| The Economy of the Caliphate | 636–1099 | 47 |
| The Merchant Republics | 1100–1530 | 46 |
| The Age of Coal | 1560–1914 | 48 |
| The Transformation of Japan | 1600–1914 | 48 |
| The Wealth of Civilizations | all six, with ten threads through twelve journeys | 18 |
| What a Day's Work Was Worth | comparison | 13 |
| Feeding the Great Cities | comparison | 9 |
| States, Merchants and Lenders | comparison | 11 |
| Iron, Coal and the Road to Industry | comparison | 10 |

Together: 321 sources, 578 observations, 104 conversions, 10 comparisons with 77 worked rows and 20 refused ones, 10 threads with 121 stops, 113 figures with 1,722 points, 94 plates, 62 people and institutions, 54 words, 70 passages in their original languages and 166 dated events.

## Verification

* 98 unit tests (10 new) and nine browser suites (one new, `tests/economy.cjs`). One suite, `biography`, timed out once while two others ran beside it and passed when run alone.
* Rehearsed on a fresh copy of the live library: migration 11 to 12, then all eleven Studies. Loading twice changes only revision counters and dates.
* Every widget of all eleven Studies was scrolled into view in headless Chrome on that copy: 347 widgets, no script error.

## Performance

Headless Chrome on a copy of the real library, on a laptop under other load.

| Measure | Result |
|---|---|
| Loading all eleven Studies | 18.9 s |
| A journey Study opened until its first map panel is drawn, alone | 3.6 s |
| The same with three browsers at once | 5–12 s |
| Every widget of one 49-widget Study scrolled into view | 17 s |

## Limitations

* The comparisons cross places and centuries. Most are graded *order of magnitude*. The years were taken where records survive, not chosen as a sample.
* Translations by Claude have had no specialist review.
* There is no figure for income per person. The library does not offer one where nobody measured it.
* Interest rates in Tokugawa Japan are missing: the one series found is in a draft whose authors ask not to be cited.
* Links to Scriptorium work only on this computer and only while it is running. Econoland has no matching historical records, so nothing links to it. The unit and conversion conventions are documented for later use there.

## Rollback

Stop Vox, set the installed checkout to `56a87e4`, and put back `before-VOX-019.sqlite3` from the library's backup folder. Version 1.18.0 does not open a schema 12 database, so the code and the database go back together. The new picture files can stay.

## Execution

Claude Code with Claude Opus 5.6 (`claude-opus-5-6`). One agent designed, built, checked and edited everything. Six research agents each gathered one dossier from public sources. Local computer only: no paid interfaces, rented computers or uploads.

## Previous release

# VOX-018 · Civilizations in Motion: The Living Atlas

Vox 1.18.0 · SQLite schema 11, additive · 25 December 2026 Eastern · built from e95b1ab1 (VOX-017). [Journeys guide and contract](docs/JOURNEYS.md) · [research record with every source and licence](docs/research/VOX-018.md).

## What changed in the code

* **Journeys.** A journey is a dated geography: places with dated population figures, routes, periods, events, passages and plates. It is loaded through the `vox.journey/1` contract (`journey-import`) and shown by one new widget type, `journey`, in six views: map, chronology, places compared by period, passages, gallery and single plate. The map uses the Cartography renderer and the shared geographic library. Choosing a period redraws places, routes and, from 1886, the borders of that year.
* **Plates.** Pictures are stored with their maker, date, holder, licence and nature. A later representation, a reconstruction and an illustration are labelled as such wherever the picture appears.
* **Old and uncertain numbers.** Figures accept years before 1000 and before the common era, a logarithmic scale, ranges drawn as bands, hollow marks for estimates, and dated annotations. Each population figure states whether it was counted, registered at the time, estimated later or claimed by a contemporary.
* **Joined instruments.** A journey links to Biography profiles, Language expressions and essays, Quant figures and Cartography maps. Essays can show plates. The left menu has a Journeys index.
* **Schema 11** adds the tables `journey` and `plate`. Nothing existing is altered.
* A defect found while testing: a link to a journey made the Biography profile of a linked person fail. Fixed, with a test.

## Research

Six journeys, each a saved Study that argues one question and states what speaks against its own answer:

| Journey | Period | Widgets |
|---|---|---|
| The Monsoon Exchange | 30 BCE–1650 | 45 |
| The Paper Road | 100–1500 | 44 |
| The Canal and the Throne | 584–1912 | 42 |
| A Mountain of Silver | 1545–1825 | 44 |
| The Forge on the Lakes | 1850–2020 | 54 |
| The City at the Strait | 330–2020 | 48 |

Together: 341 sources, 137 figures with 4,665 points, 79 plates, 54 people and institutions, 53 words, 55 passages in their original languages, 151 dated events, 170 places and 59 routes. The public record lists each source, its licence and what was done to it. The loaded Studies and the picture files stay in the owner's workspace.

## Verification

* 88 unit tests (9 new) and eight browser suites (one new, `tests/journey.cjs`) passed on the release code.
* The installation was rehearsed on a fresh copy of the live library: migration 10 to 11, then all six journeys. No earlier row in any table changed or disappeared, apart from revision counters and four cleared cache rows. Loading twice changes nothing.
* Every widget of all six Studies was scrolled into view in headless Chrome on that copy: 277 widgets, no script error.

## Performance

Headless Chrome on a copy of the real library, one run each, on a laptop under other load.

| Measure | Result |
|---|---|
| Migration to schema 11 | 2.4 s |
| Loading six journeys | 17.7 s |
| Study opened until its first map panel is drawn | 2.9–5.9 s |
| Every widget of one Study scrolled into view | 43–59 s, including fixed waits |

Maps and pictures load only when scrolled into view. Thumbnails are 420 px; full plates are at most 1600 px.

## Limitations

* Historical routes are schematic lines between recorded stopping places unless marked as surveyed.
* Before 1886 the map shows modern coastlines and no political borders. The borders layer (CShapes) is non-commercial and stays in the local library.
* Translations of passages are from a cited edition where the record names one. The others, from ten languages, are by a language model and have had no specialist review.
* Many early figures are single estimates. They are shown as marks or ranges, not joined into series.
* Links to Scriptorium and Econoland open those applications on this computer and work only when they are running.

## Execution

Claude Code with Claude Fable 5.2 (`claude-fable-5-2`). One agent designed, built, checked and edited everything; six research agents of the same model each gathered one dossier from public sources. Local computer only: no paid interfaces, rented computers or uploads.

## Earlier release

# VOX-017 · The Social Anatomy of Economic Discontent

Vox 1.17.0 · SQLite schema 10, unchanged · 24 December 2026 Eastern · built from 7e611f79 (VOX-016). [Viewing guide, methods and contracts](docs/LANGUAGE.md).

## What changed in the code

This is a research release. The instrument changed only where the research met an obstacle.

* **French.** The Language instrument has a French function-word list and separates elided articles and pronouns, so *l’assistanat* and *assistanat* are one word. Offsets still point at the original text. Other languages are counted as before.
* **Source.** The registry gained the *Grand Débat National*, the French national consultation of 2019, under Licence Ouverte 2.0, with its order and known omissions.
* **Row labels.** Long labels in narrow bar charts lost their first letters. They are now shortened at the end.

## Research

The research is private and stays in the owner's workspace: four Studies, four essays, six findings, two briefings, 33 figures, 14 explained expressions, 15 records of public authors and officials, and two French collections of 690 texts each. Every quotation is compared with the stored text on import. Every finding states what speaks against it.

## Verification

* 80 unit tests, one of them new, and all seven browser suites passed on the release code.
* The installation was rehearsed on a copy of the live library. No earlier Study, revision, text, figure, expression, person or claim changed. The 14 shared themes gained French terms; their terms in other languages are identical.
* The owner's route was walked on the real records: Study, figure, essay, expression, map, person, original text. The same route works in Vox 1.16.0 with the new records.

## Performance

Headless Chrome at 1500 × 1000 on a copy of the real library, one run each, on a laptop at about 94% processor load.

| Measure | Result |
|---|---|
| New Studies, until the first figure is drawn | 0.7–1.8 s |
| Figure · expression · essay | 0.3 s · 0.8 s · 1.1 s |
| Map opened from an expression, with a fixed wait of 2.5 s | 3.6 s |
| A comparison never calculated before | 1–8 s, once |

## Limitations

* Consultations, petitions and polls are not populations. Shares describe the texts.
* The French texts answer set questions about tax and public spending. The consultation's own analysts found that richer and better-educated départements wrote more.
* French explanations and translations are by a language model that read the sources. No native speaker has reviewed them.
* The constituency results have no map layer, because map indicators belong to the shared geographic library.

## Execution

Claude Code with Claude Opus 5.6 (`claude-opus-5-6`). One agent wrote and checked everything; helper agents only fetched public web pages. Local computer and public data only: no paid interfaces, rented computers or uploads of research.

## Previous release

# VOX-016 · The Cultural and Language Observatory

Vox 1.16.0 · SQLite schema 10 · 23 December 2026 Eastern · built from ac76d1ded058beb4327f40c88beec44c0ff5e89f (VOX-015). [Viewing guide, methods and contracts](docs/LANGUAGE.md) · [instrument architecture](docs/INSTRUMENTS.md).

## What changed

Language and Culture is the third full research instrument. One module serves a Study widget with eight views, a full workspace and openings from any dossier, place, tag or original passage.

* **Reading.** Essays, regional briefings and findings by a named author. Figures, expressions, people and quotations open from the text. A finding must say what speaks against it.
* **Lexicon.** Explained expressions with reading, literal and natural translation, uncertainty, sources, counted use and related words in other languages. Pointing at such a word in any original text finds its explanation before the dictionary entry.
* **Comparison.** Up to six samples by collection, period, order and size: shared themes, distinctive and common words, word clouds with or without English. Every word and share leads to its passages.
* **Numbers.** Official statistics and counts from texts, in separate lists, each with definition, limits, source and table.
* **One selection.** A country chosen on a map filters the language panels, and the reverse. Place dossiers in Cartography and person dossiers in Biography show what the instrument holds about them.

Existing data are preserved. The migration backs up the database and adds eight tables. No earlier table is rewritten.

## Research

The research itself is private and stays in the owner's workspace: four Studies, 19 written pieces, 68 explained expressions in six languages, 32 figures (20 official, 12 counted) and 18 records of public authors and officials. It rests on twelve bounded collections of 7,042 texts, drawn once from public records in the United Kingdom, Taiwan, South Korea, Spain, Brazil and Japan. A text that matches two subjects is held in both collections, so there are 6,550 distinct texts. Nothing was collected from Reddit or behind an access control. Only short excerpts of Japanese testimony are kept, because rights in a speech may stay with the speaker. No author name of an ordinary contributor is kept.

The source registry gained six entries with rights, order and known omissions.

## Verification

* 78 unit tests and seven browser suites passed on the release code, including nine new unit tests and the new Language workflow.
* The Language suite walks the owner's path with invented records: a Study panel follows a country, an essay opens a figure, a quotation, its original text and its source, a comparison opens passages, an expression opens the map and returns, a person opens Biography and returns, and an essay is added to the Study and survives a reload.
* The importer compares every quotation with the stored text. The package has none that fail.
* The upgrade and the full installation were rehearsed three times on fresh copies of the live data.

Defects found by looking at the real screens and figures, and fixed:

* Counts for one finding used a denominator that included unrelated collections. It was recounted.
* 6% to 11% of the Taiwanese texts are near-copies sent in again. They are kept and disclosed. Counting one copy of each moves no theme of a whole collection by more than 2.4 points.
* Web addresses were counted as words. They no longer are, for new collections.
* Opening two pages at once could refuse connections; the server accepted five waiting requests and now accepts 64.

## Performance

Measured on this laptop in headless Chrome at 1440 × 900 on a copy of the real library. Median of three pages unless stated.

| Measure | Result |
|---|---|
| Vox opening, VOX-015 · VOX-016 (seven alternating runs each) | 0.81 s · 0.74 s |
| New Studies, until the first panel is drawn | 0.55–0.96 s |
| Workspace · one country | 0.25 s · 0.12 s |
| Lexicon · search in it · one entry | 0.14 s · 0.30 s · 0.29 s |
| Comparison · passages behind a theme | 0.47 s · 0.16 s |
| A comparison never calculated before | up to 5 s, once |
| Cartography Study with 3 maps, VOX-015 · VOX-016 (one run each) | 1.0 s · 1.2 s |
| Server memory after the Language run | 48 MB |

Single Cartography runs differed by up to a second between repeats on a laptop in use. The alternating runs show no difference beyond that noise.

## Limitations

* Petitions, a poll and parliamentary testimony are not populations. Shares describe the texts.
* The Korean source is an archive holding a 5% sample for 2017 and 2018 only. The Madrid file was read from a public mirror because the city's server refuses automated requests.
* Theme lists differ between languages, and longer texts match more themes. Vox says so beside a comparison.
* Translations and explanations are by a language model that read the sources. No native speaker has reviewed them.
* Coverage of China has explained expressions, a briefing and official figures, but no new text collection.

## Execution

Claude Code with Claude Opus 5.6 (`claude-opus-5-6`), one agent, no subagents. Local computer and public web pages only: no paid interfaces, rented computers, purchases, uploads or scheduled collection.

## Previous release

# VOX-015 · The Cartographic Observatory

Vox 1.15.0 · SQLite schema 9 · 23 December 2026 Eastern · built from 95427db6f3e91661e95b6d4edc98cfe4169ae2a3 (VOX-014). [Viewing guide and contracts](docs/CARTOGRAPHY.md) · [instrument architecture](docs/INSTRUMENTS.md) · [shared geographic library](https://github.com/kurthellis/omni-compute/blob/feature/geo-library-001/docs/geo-library-001/LIBRARY.md) · [publication report](https://github.com/kurthellis/omni-compute/blob/feature/geo-library-001/docs/geo-library-001/PUBLICATION.md).

## What changed

Cartography is the second full research instrument. One map module serves a Study widget, a full workspace and an opening from any dossier, tag or country. A widget opens in the workspace with its layers, filters, selection and position, and the workspace can save back to it.

* **Places.** 290,504 searchable countries, divisions and towns. A place dossier joins what Vox already holds: people and institutions by kind of association, figures with their years, infrastructure, and Studies.
* **Layers.** 42 layers from the shared library, with order, opacity, legends, filters, a year control where the source has dates, and sources and limits one click away. World Bank indicators for countries, census figures for US counties and Ohio tracts.
* **Work on the map.** Comparison of two to four places, two linked maps, distance and area, drawn areas, parcel filters with exact totals, and saved maps for any Study.
* **One selection.** `vox.query/1` gained `region` and `area`, so Biography, Quant and Cartography filter each other.

Existing data are preserved. The migration backs up the database and adds four tables. It never edits a recorded place name; the link to a canonical place is kept beside it with its method and certainty.

The library is a shared Omni resource. Vox reads it from `C:\ESL\Library\Geography` and works without it.

## Demonstrations

**Geography of Influence · four countries.** Three maps, two Quant widgets and a directory over the VOX-014 research. Selecting a country on a map filters the others. 59 of 353 records have a recorded place; the map states the other 294 instead of guessing. 26 institution seats were added from the Research Organization Registry, each with its evidence. That package stays in the owner's workspace, like the VOX-014 research.

**The Land Observatory · central Ohio.** Seven maps of public records for Franklin County: 495,379 parcels with acreage, land use, recorded sales, estimated road frontage, slope, soil, flood zones, wetlands, roads and buildings, beside 549,390 state well logs and 7,437 USGS wells. No owner name or mailing address was requested. Landowners' names inside USGS well titles were replaced with the county well number.

## Verification

* 69 unit tests and six browser suites passed on the release code: the new Cartography workflow and the five existing ones (Biography, browser, newsroom, observatory, pulse).
* The Cartography suite builds an invented library and walks the owner's path: add a map to an existing Study, select a region, filter Quant, open the workspace, inspect a parcel and its sources, compare, save, restart and reopen.
* The upgrade was rehearsed on a copy of the live data. Row counts in existing tables changed only by the additions named above, and a second run added nothing.
* Estimated frontage was checked against the county's own wording. Of parcels of an acre or more, 62 % of those addressed as "rear" are flagged as having no road at the boundary, against 12 % of the rest.

Defects found by looking at real maps, and fixed:

* The tile encoder skipped the main outline of some repaired shapes. Canada, Australia and Chile showed as "no value", and Antarctica filled the southern sea. Every polygon layer was redrawn and the encoder has tests for it.
* The first frontage rule flagged 7,500 rural parcels (50,000 acres) whose legal boundary runs along the road's centre line. The rule now counts them as fronting the road.
* A direct link to a map lost its address before the map opened, and switching the theme left the map in the old colours.

## Performance

Measured on this laptop (Intel UHD 620) in headless Chrome at 1440 × 900 with the real library. Median of three runs, each in a new browser.

| Measure | Result |
|---|---|
| Vox opening, VOX-014 · VOX-015 | 0.77 s · 0.76 s |
| Vox server start on a new copy of the data, VOX-014 · VOX-015 (includes the one-time upgrade) | 0.4 s · 1.5 s |
| Workspace, first opening · reopening, fully drawn | 1.5 s · 0.7 s |
| Place search | 0.23 s |
| Country dossier with the map moved to it | 0.9 s |
| Indicator for all countries · tag filter | 0.23 s · 0.14 s |
| Study with 3 maps · Study with 7 maps, first map drawn | 1.1 s · 1.2 s |
| Panning and zooming: no layers · one · two · five layers | 60 · 54 · 50 · 48 frames a second |
| Slowest 5 % of frames with five layers | 39 ms or more |
| Adding a layer · hiding · showing | 0.10–0.33 s · 0.11 s · 0.27 s |
| Requests by a hidden layer after moving the map | 0 |
| Filter over 495,379 parcels, first · repeated | 0.06 s (0.47 s once, with a cold disk cache) · 0.03 s |
| Parcels inside a drawn area (23,561) | 0.73 s |
| Page script memory: before · five layers · Study | 1.9 · 15.4 · 13.9 MB, without map worker and graphics memory |
| Server memory after the whole run | 95 MB |
| Whole run of 25 steps | about 270 local requests, 16 MB |
| Same steps with a catalogue ten times larger (320 entries, 1.4 MB) | within the spread above, except showing a layer (0.33 s) and memory (+2 MB) |

Only maps on screen run; a Study keeps at most two live and shows a still picture for the rest. Not measured: reading the library over the internet. The browser asks for the same small byte ranges either way, so about 270 reads would cost about $0.0001 in R2 read requests. That is a projection.

## Limitations

* Cartography covers the research Vox holds. A blank country means no record, not no influence.
* Parcels, sales and zoning cover one county, and zoning only the City of Columbus. Dates differ by layer.
* Frontage, flood and wetland values are screening indicators. They do not settle access, title, wetland status, flood risk or development rights.
* Soil water tables are survey estimates for a typical year. Many USGS levels are decades old. No surface is drawn between wells.
* World boundaries are generalized and follow one source, geoBoundaries; disputed areas are named as such.
* Below zoom 13 only larger parcels are drawn. Counts always include every parcel.
* The USGS mineral database could not be downloaded and is listed as proposed.
* Nothing has been published to R2. The library is staged on this computer for the owner's one-step publication.

## Execution

Claude Code with Claude Opus 5.6 (`claude-opus-5-6`), one agent, no subagents. Started 2026-12-23 03:29 UTC; the shared library in Omni was built in the same session. Token counts from the session log up to this report: 436,939 output, 1,395,845 cache writes, 52,192,728 cache reads, 460 uncached input. List-price value was not calculated.

Local computer only: no cloud jobs, paid interfaces, purchases, uploads or scheduled collection. Preparing the final library files took about 3.8 hours of processing, partly in parallel on a laptop in use; wetlands (76 min), rivers and lakes (29 min) and boundaries (25 min) were the longest. Several layers were drawn twice because of the encoder defect. Headless Chrome ran for roughly 15 minutes in all; that figure is an estimate.

## Previous release

# VOX-014 · Anatomy of Influence

Vox 1.14.0 · SQLite schema 8 · 22 December 2026 Eastern · built from 0854b2421d3ed99c703929dacd5be3064b852e40 (VOX-013). [Biography guide](docs/BIOGRAPHY.md) · [instrument architecture](docs/INSTRUMENTS.md) · [fictional package](sample/knowledge.json). For the exact public revision run git log -1 --format="%H" --grep="VOX-014: Anatomy of Influence".

## What changed

Biography is the first full research instrument. One canonical record per person or institution carries typed, directed, dated claims, each with a certainty label and its evidence. The same capability appears as a compact or expanded widget in any Study, as a full workspace over the Study, and as a contextual tool from any speaker name, regional profile, directory institution, tag or map place. The workspace has a searchable directory with country, tag, relationship and place filters, a dossier in eight tabs, cross-country tag browsing, comparison of up to four records, source verification and personal notes.

Authority is recorded as separate judgments in words across seven dimensions, each dated and attributed. There is no score. Religion, ethnicity, language, culture and ideological tradition can be saved only from a cited source with its wording. Shared membership of an institution is shown as indirect context, on request, and labelled as not being a relationship.

A small registry declares seven instruments (Biography, Quant, Cartography, Newsfeed, Chronology, Language and culture, Networks) with the data they read, their queries and the selections they accept and emit. Biography is complete. A first Count widget reports counts with the population, the number counted and the number missing. The existing Study map now carries typed associations (birthplace, residence, jurisdiction and others), opens dossiers and emits a place selection that linked Biography and Count widgets follow. The other instruments are existing widgets registered under the shared contracts; their workspaces are described, not rebuilt.

Existing data are preserved. The migration backs up the database, then creates canonical records from regional profiles, the institution directory and curated speakers without rewriting them. Regional pages, layouts, notes and earlier revisions are unchanged.

## Verification

Run on Windows with Python 3.12 against the working tree that became this commit.

* 60 unit tests passed, including six new ones for migration, preview and repeatable import, one identity across sources, the evidence and tag rules, network, places, counts and notes, and widget configuration across revisions. Two older tests that pin the schema number were changed from 7 to 8.
* tests/biography.cjs passed in headless Chrome. It opens an existing Study, adds and configures a Biography widget, expands it, opens the workspace, follows a relationship and a tag across two countries, inspects evidence, compares two records, saves a note, sends a birthplace to the Study map, filters linked widgets from the map, restarts the server and reopens the Study with the configuration intact. It then opens a dossier from a speaker name and checks a 390 pixel view.
* The four existing browser suites passed unchanged (browser, newsroom, observatory, pulse).
* The workflow test found three defects that were fixed: typing in the workspace search also started a library search; a person dialog stayed open over the workspace; a late style change shrank the clickable area of result rows.

## Measurements

Single workstation, one run each unless stated. Browser times include automation and layout.

| Measure | Result |
|---|---|
| Migration of a copy of the owner library (17 MB) to schema 8, including the canonical build | 1.8 s; reopening afterwards 0.007 s |
| Study opening, fictional seed · copy of the owner library | 1.2 s · 1.0 s |
| Biography widget expansion in place | 0.34 s |
| Workspace opening, seed · owner copy | 0.34 s · 0.69 s (3.7 s before the library preload was removed from this path) |
| Dossier opening, owner copy | 0.41 s |
| Tag across countries, seed · owner copy | 0.88 s · 0.30 s |
| Map selection filtering two linked widgets (two clicks) | 2.0 s |
| Reopening the Study after a server restart | 0.73 s |

Synthetic benchmark, tests/knowledge_benchmark.py: 5,000 people, 400 institutions, 35,015 claims, 26 MB. Median of five, first read after a write · repeated read from the shared cache.

| Query | Cold ms | Warm ms |
|---|---|---|
| Directory first page | 15 | 0.2 |
| Directory by country and tag | 13 | 0.2 |
| Text search | 7 | 0.2 |
| Directory by place | 61 | 0.2 |
| Record card | 0.4 | 0.4 |
| Person dossier | 5 | 6 |
| Most connected institution dossier | 33 | 34 |
| Direct network · with indirect connections | 1 · 31 | 0.2 · 0.3 |
| Tag across countries | 123 | 0.2 |
| Tags in use | 231 | 0.2 |
| Count by country · by institution | 9 · 210 | 0.2 · 0.2 |

Building that library through the package importer took 188 s, about 5 ms a claim. The importer validates each claim individually and is not tuned for bulk loads.

## Research demonstration

Four packages, kept in the owner's local workspace and outside Git: China, Brazil, Zambia and Namibia. Twenty people and the institutions needed to describe them; 365 claims. Every documented, reported or disputed claim cites a page that was opened during the session, with a quotation checked by script against the fetched text (two quotations from a two-column United Nations PDF were checked by eye). Sources are mainly official and institutional pages in Chinese, Portuguese and English.

Documented cross-country links include the United Nations Institute for Namibia in Lusaka, inaugurated by Kenneth Kaunda in 1976 and directed by Hage Geingob until 1989; SWAPO's years in Zambia; the Tanzania–Zambia railway agreement with China; Dilma Rousseff's presidency of the New Development Bank in Shanghai; and a recorded meeting between Wang Huning and Hakainde Hichilema in 2024. Transferable tag clusters such as Study abroad, Public universities, Appointed office and Journalists cross all four countries; Central bankers and Economists cross three. Where nothing was found, such as a Namibia link for the Chinese economists, the record says unknown.

Limits of the research. It is a small selection, not a survey of any country. One Zambian parliamentary page was fetched with certificate verification disabled because the site's certificate chain is broken. Some profiles rest on pages probably supplied by the subject's office and are marked reported. Several appraisals come from undated pages and carry the date they were read. One ideological label proposed for a Chinese economist was not saved, because he is not quoted naming it; his own words are recorded as a position instead. A thinly supported religion claim was removed. The researchers had attached ideology and language tags (for example Marxism, Nationalism, Liberalism) to records where no cited source names that tradition. The application now withholds such tags unless a sourced claim of that kind carries them; 27 uses were withheld and three remain, each on a sourced claim (Zambian Humanism for Kaunda, new structural economics for Lin, Pan-Africanism for Nujoma).

## Limitations

* Cartography, Quant and Newsfeed are adapted and specified, not rebuilt. There are no regions, routes, choropleths or time controls yet. The Count widget covers canonical records only.
* No coordinates were added. Places from the research appear in lists and branches, not as points.
* Legacy directory relationships without a clear type appear as Documented association with their original wording. Library speakers matched only by name need the owner's confirmation.
* No portraits were fetched. Existing cached portraits are reused.
* Two researchers described some of the same facts in different words, so a few relationships appear twice (for example Hage Geingob leading the United Nations Institute for Namibia, once from Namibian and once from Zambian sources), and one city is filed under two branch spellings. They were left as separate sourced claims.
* The directory shows at most 300 records for one tag and 200 per request elsewhere.
* Two instruments' widgets (Biography, Count) follow the shared selection. Newsroom and Observatory widgets do not yet.

## Execution

Claude Code with Claude Fable 5.2, one main agent and four parallel research subagents (one per country). Local workstation compute only: Python, SQLite and headless Chrome. No cloud jobs, paid APIs, paid translation, monitoring or scheduled collection. Research subagents used 835,111 tokens in total (189,258 · 194,807 · 228,496 · 222,550). Main-agent token use and all monetary cost are unknown. Wall time from session log timestamps, first message to the release commit: about 1 hour 25 minutes (started 2026-12-23T01:35Z). Measured local compute within that: headless Chrome suites about 285 s for the four existing suites and 45 to 280 s for each of roughly twelve runs of the new workflow test; the synthetic benchmark 196 s; unit suites 21 to 48 s a run. Research subagents ran 15 to 21 minutes each in parallel. Rework: the workflow test was repaired through about ten failing runs (seven test faults, three application defects); one mistaken whitespace cleanup of two new files was reverted; the tag guard was added after an audit of the imported research.

## Previous release

# VOX-013 · People and institutions

The regional reading ribbon now opens a searchable directory. An institution connects people through dated relationships with evidence links. Publications point to the original library records. See [the curator guide](docs/VOICES.md).

This release integrates Vault navigation and per-region economic selection. Regional Intelligence Journal v1 ships as a reusable layout. The public application contains no owner directory, private Study snapshot or local media. Database schema 7 is unchanged. Older regional packs work without directory data.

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
