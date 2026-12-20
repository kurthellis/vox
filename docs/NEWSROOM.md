# The Living Newsroom

Vox 1.4 opens on the Newsroom. The sidebar still opens the same Studies, library and saved evidence. Private reading lists, briefings and research live in the workspace database. A fresh workspace starts with its own original sample and an empty queue.

## Follow a lead

1. Open **Sources**. A channel can represent a journal, research group, podcast, institution or individual. Use the named contributor field for an actual individual. A publication’s byline and the speaker of a passage are separate records. A channel never assigns a speaker to text.
2. Save the public reference, credit, area, topic labels, method and rights limits. Manual records are bookmarks for human inspection. An enabled feed becomes eligible for a check after the specified minimum interval. Pausing preserves its entries.
3. Choose **Manual check** for up to six eligible feeds, or **Check now** for one. **Add link** works without a feed. Publication dates accept a calendar day or a timestamp with an offset. Leave an unknown day blank. Use the note for a publication month or version.
4. In **Review queue**, open a lead. Read the original, check the byline and date, then select **Start inspection**. Record an access limitation in **Correct record** and mark the item inaccessible if appropriate. The archive allows a return to the queue.
5. **Supply permitted text** accepts plain text, SRT, VTT or a [structured package](AGENTS.md). Record inspection level and permission truthfully. A source can have a fully inspected original and only a short retained excerpt. Text and subtitle imports create literal, searchable passages. For an additional reading, open a passage and choose **Add statement**. A first structured extraction against the same supplied text must preserve its speakers and passage boundaries. Keep a changed text as a confirmed revision. Previous evidence stays in the library.
6. Read each claim and its caveats. **Overlooked detail** marks a specific observation worth finding later. In a structured package set `minor` on that statement. Inspect all such statements inside the source. The overview and briefings select one representative observation per source to limit repetitions.
7. Open **Why this surfaced** to see relevant terms, candidate Studies and prior map evidence. **Connect to a map** adds a separately reviewable reading. A challenge requires an explicit relationship. Check the selected Studies before accepting. Acceptance adds links and updates the queue stage. It leaves every issue and map review decision intact. Rejecting a queue item hides it from active results and preserves library evidence and any existing Study links.
8. Use the same **Story** text for related releases. Sort by publication date and check dates, votes, measurement units and revision history. Give supplementary commentary a separate label when it could be mistaken for another event.

## Tune the front page

Open the preferences button beside **Add link**. Select sections and change their order. The first populated section supplies the lead. The overview shows at most two more distinct sources per section and links to filtered results. The full queue has filters for stage, source, Study, story, watchlist and last activity. Activity windows use the time of the last change. An older publication first discovered more than seven days later is marked as archival. A supplied date ahead of discovery is flagged separately. A subsequent reading or correction takes precedence on the card. Inspection shows both dates.

Turn off a matching signal to exclude it from Study suggestions and ranking. Subject matches use the local tag vocabulary, aliases and parents. Confirmed passage contributors and name mentions can point to other Studies containing their work. Channel topics are labeled separately. Map matches combine shared words in explanations, questions and proposed tests with overlapping tags on other cited statements. Only a strong match to a single-Study map can suggest a Study through the map alone. Inspect the matched words and candidate evidence. A mention can refer to a different person with the same name. The ranking counts distinct active signal groups, up to three, with a preference for material in the library and then later activity. Popularity has no role.

Suggestions are computed locally at discovery, acquisition and relevant edits. After changing a board’s subjects, editing a channel or adding a question, use **Recompute suggestions** to revisit the backlog in pages of 100. The UI processes up to 10,000 items per action. The local tool accepts a starting offset for larger backlogs. A Study’s activity strip opens linked and suggested records. Hide it per Study or restore it from preferences. The strip is separate from the saved widget layout.

## Watchlists and briefings

A watchlist matches at least one alternative in each nonempty group. Combine phrases, Studies, maps, individual questions, source types, channels, people and tags. Phrases are whole sequences in the title, description, byline, story or note. A Study can match by suggestion or an existing placement. A question must have a question or test term in the suggested thread. Paused lists leave the active menus. Running a local filter makes no source requests.

**Briefings** orders available records deterministically. Choose a scope, window, order and up to 30 items, then preview and name the selection. A saved snapshot retains the displayed headlines, attribution, descriptions, claims, statuses, IDs and settings. The passage button follows the cited statement. The headline opens the current discovery. **Reuse settings** makes a new preview against current evidence. It leaves the earlier snapshot unchanged. The method on each statement identifies a supplied interpretation. A metadata-only item cannot support a finding.

## Request and failure limits

* The desk reads RSS, Atom and JSON Feed 1.x metadata from public HTTPS endpoints. Use final URLs on port 443. No redirects, sign-in, cookies, page crawling, transcript harvesting or arbitrary API credentials. Other permitted APIs can supply a locally prepared package.
* The browser checks two channels at a time. A check makes one request with an eight-second socket timeout and a 2,000,000-byte ceiling. DNS resolution and slow streaming can extend wall time. Up to 80 valid entries are parsed and the channel accepts 1–25 per changed response. This is a sampling tool. It does not backfill an entire archive.
* A feed digest and HTTP validators avoid unchanged processing. Canonical links ignore fragments, tracking parameters, default ports and parameter order. A different URL with the same substantial normalized title, dated byline and date is recorded as a possible copy. Inspect the original URLs before relying on a match. Similarity cannot establish syndication. An edited headline cannot overwrite inspected text or owner corrections.
* A failed attempt preserves earlier records. A bounded exponential cooldown starts at 15 minutes and honors longer retry advice up to one year. A lease prevents concurrent work on one feed. Checks interrupted for more than five minutes are released at startup, before the next run or from **Activity**. Each run records timing, bytes when available, result counts and failure information. The UI shows the latest 100.
* No scheduler, paid inference, model API, background process for acquisition or automatic acceptance. A human or separately authorized agent may decide whether a source merits a deeper reading. Preserve the publisher’s conditions. Public access alone does not grant redistribution rights.

## Local ToolBot interface

Run `python -m vox toolbot` for the local operation list. Use `python -m vox toolbot queue` to read a page. Additional input can be inline JSON, `@file.json` or `-` for stdin. For example, save the following as a local input file and run `python -m vox toolbot queue @filter.json`.

```json
{"scope":"overlooked","limit":5,"sort":"relevance"}
```

GET `/api/toolbot` describes the same allowlist. POST `/api/toolbot` takes `{"tool":"queue","input":{}}`. Reads are also available by GET under `/api/` with query parameters. Writes use JSON POST. No shell, agent provider or external ToolBot host is required.

| Operation | Input and behavior |
| --- | --- |
| `desk`, `checks` | Channels, preferences, watches, stories and brief IDs, or recent runs with optional channel ID |
| `queue` | Scope, study, channel, watch, story, stage, q, days, sort, offset, limit up to 80 |
| `brief`, `dispatch` | Read a snapshot or inspect a record by id |
| `channel` | Name, category, rights and method. Feed writes require endpoint and permitted true. Send id and revision to edit |
| `discover` | Title and URL with optional channel, byline, published, summary, note and story |
| `acquire` | Item id and version, permitted true, inspection and a vox/1 package. Set revision_confirmed only after inspecting changed text |
| `triage` | Item id, version, action. Use inspect, annotated, corrected, inaccessible, reject, reopen or accept with Study IDs in studies |
| `desk-save` | Kind watch or brief, name, enabled, body of filter fields. Include id and revision to edit |
| `desk-prefs`, `reindex` | Change visible sections, quiet Studies and signal switches, or recompute local suggestions from offset |
| `check-channel`, `desk-recover` | One explicit network check by id, or local interrupted-run recovery |

## Portability

**Workspace data** provides backup and restore. A database backup includes queue history, watchlists, original packages, evidence, notebooks, layouts and saved briefing snapshots. An [exported map](MAPPING.md) carries only selected evidence and its relevant discovery provenance. Check for personal information and rights constraints before sharing any export. No Econoland data transfer or quantitative test execution is included.

## Following an idea into a study

Vox 1.5 uses `GET /api/opening` for the first desk snapshot. This includes the visible selection, preferences, tags and navigation. Use `workspace` for full Study documents. New discoveries may point to an existing [Observatory](OBSERVATORY.md) record via the same source or a strong thread match. Inspect the passage before linking it. These suggestions do not update a plan, start a calculation or endorse a conclusion.
