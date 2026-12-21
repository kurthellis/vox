# VOX-009 · Regional Intelligence Desk

## Open the desk

Open Vox in Omni and choose a Study from the left rail. The Newsroom remains the start page. The owner installation includes a regional comparison, a Southeast Asia desk and a Thailand case study. Private sources, language notes, portraits, screenshots, market snapshots and investigation reports stay on the owner's machine. A clean installation supplies reusable widgets and layouts.

**Start with the photograph and the map.** A city view provides geographic context. A historical photograph can predate the reported event. Select a photograph for the photographer, source and terms. A marker opens the corresponding research. A plus sign counts nearby location records, including shared sites, and opens a choice of sources. It does not measure activity or opinion. Choose a layer or branch to narrow the map. Population gives national context for the mapped subjects. Place records without coordinates remain in the list. Use the evidence link for precise wording.

**Compare people.** Who Said What places distinct speakers first. A name opens the person's background and dated passages within this selection. The full contributor record opens the older profile and claim-map tools. A printed corporate statement, a reporter's paraphrase and an individual's direct words are different evidence. Read the wording label and date before treating them as a position. Co-attendance documents an event, not agreement. The Contributors panel also distinguishes background scholars without attributed statements.

**Read across languages.** Combined pairs the original with an English rendering and any supplied reading. Original hides the English. Reading and Latin script expose the available pronunciation aids. Check whether the reading applies to a key phrase. Some sources have no defensible reading. English falls back to original wording where necessary. On a phrase, inspect components, context, related expressions and exact matches within the visible excerpts. Save to Cultural Lexicon to retain a personal entry. Its original passage is available from the Lexicon. Export vocabulary object downloads one provisional object, which can contain licensed text. Public Pulse retains its own original-language measures and separate personal export.

**Use the legend.** Select a value to see the relevant passages without leaving the desk. Edit colors sets a dimension and a per-Study palette. Dots and rules carry the color, while text retains the theme contrast. Choose Source context to classify a source in the current Study. Keep subject country, publication country, scale, locality and the community discussed separate. Language and source category belong to the library record. Leave unknown fields blank. A language is not a person's nationality or ethnicity.

## Build another desk

Select New Study and choose Regional desk, Country desk, Province or metro, Language community or Cross-border. Link sources through the source library. Add Place associates a published source, event, industry, contributor's professional location or other subject with a path and optional coordinates. Use reported, confirmed, approximate and unknown deliberately. Additional named fields cover ports, infrastructure and corridors. Keep a note of the evidence for the location.

The widget menu edits headings, width, density, position, pinning and background. Drag headings on desktop. Set the lead dispatch source with its Source filter. Change the investigation text in its editor. A new desk can reuse a saved arrangement. History restores older arrangements. Returning to a pre-upgrade layout keeps the newly linked library records available. Restoring an entire database instead also changes personal data. Back up the SQLite workspace and the separate media folder together.

A declarative example for the existing study CLI follows.

```json
{
  "name": "A regional reading desk",
  "template": "Cross-border",
  "dimension": "subject",
  "mode": "combined",
  "palette": {"subject|Thailand":"#5751af","subject|Vietnam":"#247758"}
}
```

For explicit widget lists omit template. The reusable types are dispatch, geo, correspondents, network, journal, register, chronicle, vocabulary, markets, economy and inquiry. The register groups source counts by metadata or topic. The chronicle uses publication dates. Distributions count sources with passages in the visible selection, not the full population. An annotated source can carry one primary editorial topic. The expression cloud counts visible excerpts containing each curated term. Use Public Pulse for general token frequencies, dates, deduplication and original sample denominators.

## Markets and observation semantics

Select Day, Month or Year to compare one USD in local units between the two displayed dates. A rising number means more local units per dollar. These are snapshots, with observation dates and UTC retrieval times. No streaming or background refresh runs. The chart offers annual indicators, a year selector and one row per country. Bars encode magnitude and numbers carry signs. History dots scale independently by country. A dash is a missing value. Never compare raw dot heights between rows. Equity changes and index levels differ. Lending rates differ from central-bank policy rates.

The private snapshot is a bounded, versioned object in the existing settings table. The local regional API returns this one shared object when the first desk is opened. The application renders chart widgets near the viewport, lazy-loads photographs by digest and reuses the Atlas projection. The optional curator helper uses Pillow to downsample and strip metadata, deduplicate by the resulting JPEG digest and cap the regional media directory at 24 MiB. No runtime package installation is needed. The application never fetches remote portraits.

The read-only Econoland adapter accepts observation rows with series identity, period label, value, status, known-from date, availability basis, report sequence and snapshot ID. For each series and period it retains the latest reported vintage supplied. Retrieval upper bounds must never be labeled publication dates. The installed observation warehouse contained no Asian World Bank series matching the request. The owner snapshot therefore uses direct public observations. No Econoland application files or tables were edited. Only a curator can stage new data. Local tooling calls vox.regional.install in a transaction with the schema vox.regional/1, existing source and statement IDs, source annotations, people, image credits and optional economic series. Supply the entire reviewed pack. No network collector or scheduled feed is registered.

## Language interoperability

The regional expression download uses vox.gengo.expression/1 with surface, language tag, provisional reading, literal gloss, context, URL, statement ID, original excerpt and a zero-based Unicode code-point start and length relative to that excerpt. The [Gengo proposal](https://github.com/kurthellis/gengo/blob/134284435db4958fa3d6a27f24ffa9b967810d3f/docs/ARCHITECTURE.md) would additionally need immutable document revision IDs, full-document byte offsets and approved candidate readings. This is a handoff format, not a claim of automatic Gengo ingestion. Existing vox.gengo/1 Pulse exports remain separate. Onsei is used only for existing licensed or authorized local pronunciations in Pulse.

The [frozen comparison](https://github.com/kurthellis/vox/blob/ddf47fde0b9b76c3b58328872c2bb6b0423314ac/experiments/translation/FINDINGS.md) found clustered errors in Yoruba and written Cantonese. Reuse matching reviewed caches and prefer Luna by default. Sol handles difficult Yoruba, written Cantonese and consequential ambiguity. Google Cloud would require separate approval and appropriate terms. No service was invoked. A candidate reading or model agreement cannot verify an idiom or a person's identity.

## Design rationale

The [overview and detail approach](https://www.cs.umd.edu/~ben/publications.html), [visual hierarchy guidance](https://www.nngroup.com/articles/visual-hierarchy-ux-definition/) and [Esri dashboard guidance](https://www.esri.com/arcgis-blog/products/ops-dashboard/real-time/advice-for-clear-and-effective-dashboard-design) informed the leading question, muted map, restrained categorical marks, compact comparisons and progressive disclosure. The offline [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) layer is for orientation. City or factory pins locate approximate areas. Connecting lines are schematic and do not establish a transport route or shipment.
