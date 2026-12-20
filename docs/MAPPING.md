# Intellectual mapping

Vox 1.3.0 adds questions and evidence relationships to the existing workspace. Opening a version 3 database creates a pre-upgrade SQLite backup, then installs `vox/004.sql`. Each Study retains its saved layout, notes, source links and history.

## A five-minute investigation

1. Find a surprising statement. Open the headline and check the highlighted words, adjacent passages, public source and attribution. The text may be a short excerpt from a much longer work.
2. Choose **Connect to map → Create a map**. State a question and one plausible explanation. Describe how this particular claim bears on it. Save the reading as a candidate.
3. In **Maps**, select **Explanation** for a rival account. Open the menu on each explanation to record assumptions, an unresolved question, a possible test, plausible confounders and variables with units. The same evidence can now be added to the rival account with another rationale.
4. Add a second statement. In the reading editor, optionally link it to a previously cited claim. Read the relationship from the new statement toward that other statement. An earlier claim may also have incoming links. Removing a reading keeps the source and revision history. Remove incoming references before detaching a statement's last reading.
5. Filter by topic, source, date, statement kind, issue status or interpretation. The Study scope selects sources attached to that collection. **Across Studies** follows all the evidence for this map. The notebook remains visible through filters. Select a count to inspect the statements behind it.
6. Open a contributor's name. Expand the issue comparison, dated observations, mechanisms, predictions and original evidence. Click a position to read its rationale, exact rubric, conditions and review status. Asterisks flag candidates. A thin record cannot establish someone's general views.
7. Export a selection for empirical work. Check that the outcome, population, horizon and denominator are compatible before comparing readings. A recurring argument, a co-occurrence or a correlation cannot by itself establish causation or source independence.

## What the fields mean

The source record and attributed passage anchor the original language. The canonical statement holds its excerpt, offset, extraction method, meaning, qualifications and incidental flag. A citation records an interpretation of how that statement bears on an explanation. A factual assertion is a source claim. Verification requires a separate check of the relevant evidence. An observed disagreement carries no credibility ranking.

| Field | Interpretation |
| --- | --- |
| `studies` | Ordered list of Study IDs where the map can be opened. A map title is the research question. The working summary is exportable. |
| `threads` | Explanations with a title, body, assumption, question, test and variables. These analytical fields travel with exported evidence. |
| `citations` | One record per statement and explanation. The same statement ID can appear under multiple explanations. Each role and rationale is local to that use. |
| `stance` | `supports`, `challenges`, `qualifies` or `context` with respect to the explanation. Counts are uses of evidence. A statement may contribute to more than one count. |
| `kind` | Observation, factual assertion, explanation, causal mechanism, argument, assumption, prediction, conditional prediction, open question, counterargument, contradictory evidence or documented change. |
| `tie` and `counterpart` | Optional directed relationship between two distinct cited statements. Choose supports, challenges, qualifies, contradicts, parallels, tests or updates. An update requires a strictly earlier publication day and the same identified contributor. Use it only after checking the substance. A documented change requires an update. |
| `review` | Each reading starts as a candidate. Review of the reading is distinct from review of the original issue observation. |
| `values` | One value per dimension, bound to its exact rubric version. Condition is required for a conditional prediction. Omission means unrecorded. Flat requires an expressed expectation of stability. Expressed confidence describes the speaker's language only. |
| `notes` | Local notebook text. Prior versions remain accessible through the map clock. Keep sensitive material here. Sharing an export still shares interpretations, excerpts and original source links. |

Issue observations retain the existing [ordinal scale and status rules](DATA.md). Unscored, unknown and conditional entries remain distinct from explicit neutral scores. The changes instrument only compares expressed points from at least two publication days for the same identified contributor, issue and rubric version. It displays repeated positions even if the score stays constant. Silence has no direction. Topic connections count shared statements. Related passages use overlapping tags across sources and carry no automatic stance.

## CLI and local API

Use `python -m vox workspace` or `GET /api/workspace` for Study IDs and the `mapping` catalog of questions, dimension definitions, roles, stances and ties. Find a statement ID with `python -m vox search "inflation"`. Replace the example IDs with local IDs.

```json
{
  "title": "How long does the effect take?",
  "studies": ["macro"],
  "threads": [{
    "id": "renewals",
    "title": "Contracts reset slowly",
    "question": "Do new and existing contracts reprice together?",
    "test": "Compare matched contract cohorts and check for changes in composition.",
    "variables": "Renewal month, cohort, price per unit"
  }],
  "citations": [{
    "thread": "renewals",
    "statement": "REPLACE_WITH_LOCAL_STATEMENT_ID",
    "kind": "explanation",
    "stance": "supports",
    "why": "The cited passage describes the timing of renewals.",
    "values": [{"dimension": "mechanism", "version": 1, "value": "Staggered renewal"}]
  }]
}
```

```powershell
python -m vox map question.json
python -m vox dimension definition.json
python -m vox search --map MAP_ID --assessment candidate --stance challenges
python -m vox export --format map --map MAP_ID --out selected.json
```

* `POST /api/map` accepts the full map document. On creation, omit the revision and optionally provide IDs using letters, numbers, underscores and hyphens. Save the returned identifiers. For edits send the most recent document including its revision. A stale write fails. Current documents, index updates and history commit in one transaction. The graph snapshot records the interpretation at that revision. Issue corrections and source attribution are read from the current corpus.
* `GET /api/map?id=ID` reads a notebook. Add `revision=N` for a snapshot. `GET /api/map-history?id=ID` lists the most recent 100 revisions. `GET /api/map-evidence?id=ID` lists names and IDs of cited statements.
* `POST /api/dimension` accepts, for example, `{"id":"period","version":1,"label":"Period","prompt":"Which reporting interval does the speaker use?","choices":["Monthly","Annual"]}`. An empty list permits free text. Append successive versions with the same ID. Older readings retain the old choices.
* `GET /api/related?id=STATEMENT_ID` reads one hop. It checks up to 24 maps, returns up to 80 explicit connections and suggests up to eight other-source statements using up to 20 tags and 2,500 candidate matches. Suggestions are leads. The process caches up to 48 immutable parsed map documents. There is no background crawler.
* Search and export accept `id`, `minor=1`, `map`, `role`, `stance` and `assessment` alongside the existing filters. The mapping conditions must match a single citation. `review` filters issue observations. `assessment` filters interpretations. The board shows up to 1,500 statements per page. A map can contain up to 80 explanations and 600 readings within a 750,000-byte document.

## Portable selection

From Vox 1.4 the vox-map/1 object also includes a discovery array. Each available record links a selected source ID to the discovered URL, normalized URL, publication, discovery and acquisition times, channel and access method, rights, inspection level, signature, current event and story. Earlier library items may have no discovery record. A missing timestamp stays unknown. Notes and unrelated queue entries are excluded.

`GET /api/export?format=map&map=ID` writes UTF-8 JSON with schema `vox-map/1`. Omit `map` to export a broader filtered selection. Export is independent of the visible page, up to 50,000 selected statements. The earlier JSON and CSV paths remain available.

* `statements` carries IDs, passage references, exact quotes and character offsets, speaker, extraction lineage, publication date, available recording times in milliseconds, qualifications, topic IDs and active issue observations. `sources` supplies citation metadata, URL, rights, text availability and fingerprint.
* `maps` carries intersecting explanations, test variables and readings with dimension values. Only selected evidence participates. If a counterpart is outside the selection, its ID and tie are removed and `outside_selection` is true. Explanatory prose can still mention other sources. `links` holds original extraction links whose endpoints are both present.
* `issues` and `dimensions` include definitions at the versions used. `tags` contains the referenced topic records. `exported` is a UTC timestamp and `filters` records the selection. IDs are stable within this workspace. Use the source fingerprint, publication and passage context to reconcile across different installations.
* Private notebook text, revision history and full transcripts are excluded from this format. Keep exports local until you have checked the selected text and redistribution rights. Use a SQLite backup for complete recovery.

## Returned evidence

Map covers link to the [Observatory](OBSERVATORY.md). A link points to a plan associated with a particular version of an explanation. The latest returned finding can remain visible even when a later plan changes direction. This does not modify the original map or review its citations. `vox-map/1` includes an additive `research` array with up to 500 references to measurements attached to a selected map and a selected statement. Each carries the map and plan revisions, thread, statement, finding ID, evidence level, Investigation, run and Study. Private research notes and result payloads stay outside this export. Use a research package for a full plan.
