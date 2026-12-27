# Vox

**VOX-021 · The Anatomy of Power** adds Institutions: who could decide, pay, forbid, teach and speak in 58 institutions, from the Athenian assembly to the engineers of the Internet. Offices, relations, people, places and money follow one year, every statement says what it rests on, and there is no score of power. See the [Study guide](docs/institutions/STUDY-GUIDE.md), the [catalogue](docs/institutions/INSTITUTIONAL-CATALOGUE.md), the [findings](docs/institutions/INSTITUTIONAL-FINDINGS.md) and the [architecture](docs/institutions/INSTITUTIONS-ARCHITECTURE.md). SQLite schema 14.

**VOX-020 · The Historical Atlas of Human Civilization** joins the twelve journeys on one map and one clock, and connects them with the economic series kept in Econoland and the original texts kept in Scriptorium. Nothing is copied: a series or a passage is read when it is shown, and a missing application leaves its references readable. See the [Historical Atlas guide and contract](docs/HISTORICAL_ATLAS.md), and the [research record](docs/research/VOX-020.md). SQLite schema 13.

**VOX-019 · The Wealth of Civilizations** adds Historical Economics: old prices, wages, taxes and debts kept in their own units, compared only through conversions you can open one by one, and ten subjects followed through all twelve journeys. Six new journeys were researched for it. See the [Historical Economics guide](docs/ECONOMICS.md), the [research record](docs/research/VOX-019.md). SQLite schema 12.

**VOX-018 · Civilizations in Motion** adds historical journeys: a Study whose map changes with the period and is joined to a chronology, plates, figures, people, words and an essay that argues one question. Six journeys were researched for it. See the [journeys guide](docs/JOURNEYS.md) and the [research record](docs/research/VOX-018.md).

The previous release, VOX-017 · The Social Anatomy of Economic Discontent, taught the Language instrument to read French.

**VOX-016 · The Cultural and Language Observatory** adds Language and Culture, the third full research instrument: how people describe work, money and home in their own languages, explained expressions, official figures and comparisons whose every word leads to its passages. See the [Language guide](docs/LANGUAGE.md) and the [release record](REPORT.md). SQLite schema 10.

**VOX-015 · The Cartographic Observatory** adds Cartography, the second full research instrument: search any country, province or city, open its dossier, see the people and institutions documented there, add layers of water, land, terrain and infrastructure, and save the map for any Study. It reads a geographic library that Omni shares with other applications. See the [Cartography guide](docs/CARTOGRAPHY.md).

**VOX-014 · Anatomy of Influence** adds Biography, the first full research instrument: one canonical record per person and institution, typed relationships with evidence and certainty, shared tags across countries, and a dossier that opens as a Study widget, a full workspace or from any name. See the [Biography guide](docs/BIOGRAPHY.md), the [instrument architecture](docs/INSTRUMENTS.md) and the [release record](REPORT.md).

**VOX-009 · Regional Intelligence Desk** brings multilingual reporting, economic snapshots, photography and geographic evidence into reusable Studies. See the [owner guide](docs/REGIONAL.md) and [release record](REPORT.md).

**VOX-008 · The Intelligence Atlas** adds four editable Study templates, attributed statements, offline geographic context and reading controls. See the [owner guide](docs/ATLAS.md) and [design and verification report](docs/ATLAS-REPORT.md). Vox 1.8.0 uses SQLite schema 7. Private examples stay in the owner's workspace.

**VOX-007 · Listening Posts** — Open the sidebar to check acquisition routes and local sample coverage, import a frozen investigation or collect one eligible question. See the [field briefing guide](docs/LISTENING.md). Owner briefings stay in the private workspace.

**VOX-006 · Public Pulse** adds multilingual, clickable clouds for bounded community samples, a personal Cultural Lexicon and sourced professional roles. Start in **Public Pulse** or add a cloud to a Study. New local workspaces contain an explicitly synthetic transit exercise. Private investigations and dictionary packs stay with their owner.

[Field guide](docs/PULSE.md) · [Permissions](docs/SOURCES-PULSE.md) · [Agent tools and exchange](docs/PULSE-TOOLS.md) · [Release report](REPORT.md)

**A living research workspace for the intelligence inside public discourse.**

Vox turns long-form interviews, lectures, podcasts, documentaries, essays and public commentary into searchable, attributable observations and arguments. The goal is to uncover valuable insights, especially incidental or overlooked details, and assemble them into durable topical Studies.

Vox is not a biography collection, a political rating service, a news publisher, or a replacement for quantitative research. Sources and authors provide context for evaluating particular statements. The primary objects are ideas, claims, explanations, evidence and competing interpretations.

![The Asian Geopolitics Study in Chrome](docs/screens/study.png)

## Open Vox

Use **Vox** in the Omni Library or double-click **Launch Vox.cmd** in this checkout. The standalone command is `python -m vox serve --open`. The server listens on [127.0.0.1 port 8953](http://127.0.0.1:8953/). Use one launcher at a time. The default runtime requires Python 3.11+ with SQLite FTS5 and JSON support. No model, account or package installation is needed. The tested version is Python 3.12.10.

**Open the Newsroom.** Choose **Sources** to follow a permitted feed or keep a manual reference. **Manual check** fetches only the selected feeds. Use **Review queue** to inspect why an item surfaced, preserve a passage and decide which Studies should include it. **Watchlists** combine research interests. **Briefings** saves a selection you can reopen. No acquisition runs unattended. See [The Living Newsroom](docs/NEWSROOM.md).

Open a Study, select a headline and follow the highlighted passage. A speaker's name opens their public positions in this collection. Select a heatmap cell for every contributing statement or the column heading for the exact question. Dates are publication dates where available. An asterisk marks candidate evidence.

**Add your first source.** Choose Import source, paste text or choose a permitted file, enter the title, then preview and confirm. A plain transcript creates searchable passages and literal topic matches. Open a passage, confirm uncertain speaker labels, then use Add statement to write a headline and optionally classify an issue. To see a structured example, select Global Macro, Import source, Agent package, Load Powell example. It is a separate 2024 reading. Repeating the import links the existing record.

**Make a Study yours.** Drag a widget header to a new location or use its menu to set position, width, scope and pin. Edit notes with *italics* and **bold** using Markdown stars. The clock beside the Study title opens revisions. Link the same source across Studies from the source panel. The pushpin on an idea saves it to Pinned evidence. A new source never rearranges your widgets. Refresh the selected feed from the News feeds widget to read public links. No refresh runs on startup.

## Investigate a statement

Open a saved passage and choose **Ask a question**, **Add to question** or **Track prediction**. The [Observatory](docs/OBSERVATORY.md) keeps competing explanations, variables, expected comparisons, historical revisions, findings and subsequent interpretations linked to the evidence. Use the optional local Econoland operator for a saved test, or carry a structured research plan and result between applications. Ordinary reading, forecasts and saved returns need only Vox.

## Compare explanations

Open **Maps** in any Study. Start with an observation using **Connect to map** in its evidence window, or choose **New map** to begin with a question. Write an explanation, add its strongest objection and record what could distinguish the two. One statement can support several ideas and challenge another. Each connection has its own rationale and review status.

* Open a name to compare documented positions on one question, follow their dates and read the underlying passages. A missing reading has no score.
* Choose **Dimensions** to define a new free-text field or list of choices. Changing the definition creates a version. Older readings retain the original rule.
* Use **Across Studies** to include evidence outside the current collection. Expand **Research notebook** for private working notes. Use **Export selection** for portable claims, references, rubrics and research tests.
* Choose **Add widget** on the Study board for connections, claim timelines, source coverage, competing explanations, tests and other views. Drag or resize them like the existing cards.

See the [mapping guide and export contract](docs/MAPPING.md). A fresh installation ships with the original sample. Personal Studies and research maps remain in the local database.

## Local data

The default home is `%LOCALAPPDATA%\Vox` on Windows or `~/Vox` elsewhere. Set `VOX_HOME` or pass `--home PATH` before a command for an independent workspace. Keep it outside the checkout. First use creates the indexed workspace and sample readings. Data is local and unencrypted. Run on a trusted workstation. Other processes on that machine can reach the loopback API.

```powershell
python -m vox search "inflation" --study macro
python -m vox search --tag "Health care"
python -m vox import recording.srt --study tech
python -m vox export --study asia --format json --out asia.json
python -m vox backup
```

**Back up before an update.** Workspace data → Create backup saves a consistent SQLite snapshot under the home’s backups folder. Copy snapshots to separate storage for disaster recovery. To restore, stop only Vox, then use `python -m vox restore "PATH-TO-BACKUP.sqlite3"`. This checks integrity, saves the present state, restores the backup and runs compatible migrations. For code rollback use a known earlier working revision and a compatible backup. See [the verification report](REPORT.md).

Optional `python -m vox cache-media` downloads a bounded list of credited illustrations and official portraits into the local media folder. No images are fetched just by opening a Study. Offline copies use initials or graphic backgrounds until cached. [Credit manifest](sample/credits.json) · [Source excerpts and links](sample/reader.json) · [Additional reading](sample/turn.json).

## For researchers and agents

[Extraction protocol and API](docs/AGENTS.md) · [Data dictionary](docs/DATA.md) · [Verification and limits](REPORT.md)

The design documents below predate the working release.

[Start here](docs/START_HERE.md) · [Initial build specification](docs/VOX-001.md)

## Data and source boundaries

The repository contains code and general project documentation. Keep user research workspaces, credentials, imported texts, nonredistributable media, and personal notes outside Git. Publicly accessible content is not automatically licensed for redistribution. Preserve source URLs, attribution, timestamps, permitted excerpts, and evidence status. Never fabricate source citations or turn conjecture into established fact.
