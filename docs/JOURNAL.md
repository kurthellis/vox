# Composing a Vox journal

A Study is still one page. Choose **Intelligence journal** for an initial layout. A blank Study needs linked evidence. The edition in the owner installation uses a curated sequence and reuses existing statement IDs.

## Read or edit

The photographic dispatch and selected reports lead into voices, evidence and interpretation. Click the photo for its credit, the headline for the original passage or the speaker for a profile. The line beside a quotation describes the role recorded with the source. Profile information can describe a different date. Open the full contributor record to follow evidence into existing argument tools. A background profile can suggest further reading without contributing a quoted position.

Use ↗ to open a compact instrument in place, then ↙ to restore its footprint. The minus control still folds the entire widget. Map layers separate subject, event, contributor, industry and publication context. World returns a local preview to its full evidence extent.

At the position matrix, choose a question or search contributor names. Evidence only removes empty rows for a chosen issue or empty columns for a contributor selection. Full matrix clears these local filters within the current Study selection. The dash means no recorded evidence. Only an explicitly scored zero signifies neutrality. An asterisk marks a candidate. Open the abbreviated column label for the full rubric and select a cell for dated observations. Multiple positions may concern different conditions. Read the source before inferring a change of mind.

Edit a widget's section, width, position, colour, density and footprint. Contiguous equal section names belong together. Width 2 joins the main track and width 1 joins the companion track. Width 3 spans the page and breaks a pair. The lists flow separately within each section. On narrow screens the tracks stack. Dragging adopts the target section and pinned state. Pinning takes priority over the editorial sequence. History restores an earlier layout. Shared contributor records and media are separate from layout history.

## Agent workflow

1. Review [source acquisition](AGENTS.md), [ToolBot](PULSE-TOOLS.md) and [regional resources](REGIONAL.md). Use the existing vox/1 preview and import workflow for permitted excerpts. Preserve original text, bylines, dates, publication URL and rights. Reuse an existing source before importing. Link it to the intended Study. Use workspace and search to obtain exact Study, source, speaker and statement IDs.
2. Start from [the example](../sample/journal.json). For an existing Study include its id and current revision. Omitted Study fields survive. Supplying widgets replaces the array, so retain the IDs and custom fields you intend to keep. For a new Study omit id and revision. Link source material before expecting populated widgets. The example is a dry run and has no private IDs.
3. Pick a dispatch by source and an ordered picks list of statement IDs. Set picks on brief, correspondents and journal to choose distinct reports and quotations. Only active search results are eligible. The renderer suppresses repeated statement IDs and exact passage excerpts within the editorial sequence. Optional shared record story IDs match the same speaker and wording across sources. Different voices and quotations survive. Matrices, geographic references, source trails, timelines and argument tests remain independent.
4. Specify section, size, footprint (strings 1, 4, 16 or feature), importance, subject, freshness and related widget IDs. Importance, subject and related are editorial annotations. Order, section and size drive placement. A brief can carry updates with date, title, body and an HTTPS url for a dated editorial note. Use original publication dates. Set localRoot to a precise path such as Southeast Asia>Thailand, using exact stored path components. Use the country's cached code or a metric and year for economic context.
5. Use Study readings for original, lang, method, statement, reading, english and certainty. Preserve the exact original. Use places for documented location evidence with field, level, status, path and source. For shared translations and photo credits use the regional pack contract. A record's photo key refers to a cached image with verified caption, source URL, credit, license and digest. The tool does not fetch photographs.
6. Optional top-level profiles are keyed by an existing speaker ID or regional profile key. Supply name, role, bio, checked and links as pairs of citation label and HTTPS URL. Add native, lens, tie and an existing image key where appropriate. Use background true for an unquoted reading recommendation. A regional record's profile key takes precedence over the speaker ID. Use roster on network widgets to choose profiles deliberately. Date each affiliation, distinguish former roles from current appointments, and say what an interview or publication actually establishes. Profiles update shared resources, so retain existing citations when supplying links.
7. Run the preview, review it, then change apply to true on the original input to commit. Preview rolls back even generated IDs. Treat preview IDs as temporary. An outdated revision fails. Make a workspace backup before editing shared resources. The command never schedules collection.

```powershell
python -m vox toolbot help
python -m vox toolbot journal-compose "@sample/journal.json"
```
