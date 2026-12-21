# VOX-008 · design and verification

## Why these layouts differ

[Ben Shneiderman’s 1996 taxonomy](https://www.cs.umd.edu/~ben/publications.html) places overview, filtering and detail in sequence. [Kelley Gordon’s visual hierarchy guidance](https://www.nngroup.com/articles/visual-hierarchy-ux-definition/) explains how scale, contrast and grouping guide attention. Vox applies proximity to keep a speaker, interpretation, excerpt and original link together. It reserves the largest surface for the question a reader comes with. Speakers lead a country or topic. Geography leads a region. A local case pairs a compact context note with a location. Up to three distinct voices appear first. Additional passages load twelve at a time. The link to an original publication is never hidden inside a provenance inspector.

The existing Study grid already supplied widths, drag ordering, filters, versioned storage and evidence navigation. Reviewing Econoland's Composer tests, declarative plan and workspace services informed the separation of reusable arrangements from instance data. Vox reuses its own revision engine. Colors organize sections without assigning an ideological score. The color picker computes relative luminance to choose light or dark base text. Some specialized chart palettes have their own colors. Verify them when choosing strong custom backgrounds.

Geography is a revisioned set of relations. Hierarchical paths support regional and local filtering across four independent layers. A map can contain locations for which no defensible point is known. Such records remain in the index. The bundled [Natural Earth 1:110m land polygons](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson) are [public domain](https://www.naturalearthdata.com/about/terms-of-use/). The conversion rounds coordinates to hundredths of a degree and negates latitude for SVG. This simple longitude/latitude view is for orientation. Coastlines omit small islands, shared points can overlap and there is no street or boundary precision. Counts describe records in the Study. No residence inference, geocoder, tiles, polling or density estimate is used.

In the private examples, the [Singapore lecture](https://www.pmo.gov.sg/newsroom/pm-lawrence-wong-at-the-s-rajaratnam-lecture-2025/) gives the national perspective. The [field experiment](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) and [support study](https://academic.oup.com/qje/article/140/2/889/7990658) use different units of work. The [TfL bus manual, p. 74](https://foi.tfl.gov.uk/FOI-0881-2425/The%20Big%20Red%20Book.pdf#page=74) supplies background on reader errors. It cannot diagnose a Tube fare. These historical examples are intentionally bounded.

## Language and compatibility

Vox reuses local JMdict, CC-CEDICT and CC-Canto entries when installed. Source and license details remain in the term view. [Jyutping](https://jyutping.org/en/jyutping/) is selected only with an explicit Cantonese tag. [Library of Congress romanization references](https://catdir.loc.gov/catdir/cpso/roman.html) and [Korean romanization guidance](https://m.korean.go.kr/common/download.do?c_file_name=d613c38d-b314-43e7-a501-48a67d99ae0b.pdf&file_path=reportData&o_file_name=The+Revised+Romanization+of+Korean.pdf) illustrate where spelling and pronunciation diverge. Offline fallbacks cover selected names, common kana, Hangul syllables, Russian letters and consonantal Semitic scripts. They are deliberately labeled candidates. They do not implement every standard or resolve sound changes, absent vowels, ambiguous names or contextual Japanese automatically.

[Gengo's proposed language engine](https://github.com/kurthellis/gengo/blob/134284435db4958fa3d6a27f24ffa9b967810d3f/docs/ARCHITECTURE.md) anticipates versioned spans and candidate analyses. The existing vox.gengo/1 exchange preserves source offsets and learning state. Study annotations live separately and require an adapter before they can supply Gengo token paths. The Onsei protocol checkout and Vox audio reader support a distinction between generation and playback. Vox still plays verified cached English clips only. No new voice generation, engine connection, provider calls or language benchmark ran. The routing helper recommends Luna or Sol as specified in the [owner guide](ATLAS.md).

## Usability walkthrough

The comparison starts on the relevant board with a matching record in view. Counts are interface actions, excluding scrolling, reading and external page load. A missing field cannot be measured as a click saving. These counts come from a walkthrough. Human reading times remain unmeasured.

| Question | VOX-007 | VOX-008 |
|---|---|---|
| Who made the statement? | Name on an insight, profile for detail | Name and available role together, zero clicks |
| Where published? | Open evidence, then follow the original | Domain and date inline, one click to original |
| What is happening nationally? | Assemble from individual insights | Read the country overview and dated developments on one board |
| National or local? | Infer from the source | Read explicit level, choose a map layer in one click |
| What does an expression mean? | Select a cloud term | Read an annotated gloss inline, or select a term for its evidence |
| Who disagrees? | Compare positions or open a claim map | Compare named statements and the competing arguments panel, then verify in Positions |
| What supports the alternatives? | One click on an insight | One click on a headline or passage for highlighted evidence |

Different outcomes are not automatically opposing opinions. In the AI example the comparison concerns task design and selection. Neither study estimates total employment loss.

## Verification record

* Windows, Python 3.12, local SQLite, headless Chrome driven by Playwright. Baseline Git revision 4b5b6d06b04d0e534229e92aea080ae8d172da88. Both servers read an isolated owner-data copy. Opening times are click to visible heading on warm runs, including browser automation overhead.
* In the final paired run, five returns to the same populated legacy board took 113, 125, 133, 117, 127 ms on VOX-007 and 114, 87, 121, 156, 118 ms on VOX-008. Medians were 125 and 118 ms. Earlier runs changed direction. There is no demonstrated speedup. First navigation to visible widgets plus two frames took 940 and 903 ms respectively.
* The new country, regional, topic and local openings measured 117, 91, 87 and 86 ms once each. Asynchronous cloud completion was checked separately. Chrome reported zero summed layout shifts without recent input in the observation windows, including a 750 ms dwell per example. This excludes input-related movement and does not measure every late resource.
* At 1,440 and 390 CSS pixels all four boards fit the page width. Chrome exercised evidence highlighting, map markers, layer filtering, regional drill-down, kana candidates, romaji, Chinese translation, cloud labels, saved Lexicon, images and portraits. A temporary Study retained width, tint, pin and collapse after reload. Desktop emulation does not certify touch hardware.
* All 44 Python tests passed with `python -m unittest discover`. Recovery restored the pre-edit Study documents on an isolated database. Fixed a rehearsal regression where display-only dictionary hints entered the personal export. Adjusted speaker ordering to bring language annotations forward. A local dictionary returned multiple readings for Tokyo, so the browser check accepts alternatives instead of requiring a single answer. No independent linguistic panel or owner usability session was conducted.

## Delivery accounting

OpenAI Codex (GPT-6), single-agent implementation and review. About 18 minutes through the release preparation stage on the owner's Windows workstation. Local CPU work included test servers, Chrome, database copies, the Python suite and asset conversion. No paid services, remote compute jobs, monitoring, automated translation or model calls were enabled. Direct additional service spend was $0. Platform inference cost, token count, effort preset, aggregate CPU/GPU time and energy were unavailable. Rework is included in elapsed time. The release commit is recorded by Git and the Omni catalogue. The installation receipt and private data checks stay local.