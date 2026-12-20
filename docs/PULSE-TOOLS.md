# Public Pulse for agents

The [Listening Posts](LISTENING.md) panel adds manual collection through the application’s pulse-collect action. Keep that action owner initiated. The pulse catalog also reports local coverage for registered sources.

Read [the owner guide](PULSE.md) and [source register](SOURCES-PULSE.md). Public Pulse handles local files and the current workspace. It has no platform crawler, remote inference client, credentials or scheduler. Restrict imports to permissioned material. Keep personal research off Git. Analyzing a convenience sample does not establish demographic identity, residence, agreement, intent or a causal mechanism.

## Call the tools

Use `python -m vox toolbot help` or `GET /api/toolbot`. Each read also accepts query parameters at `GET /api/<name>`. Send writes as JSON to `POST /api/<name>`. The shared endpoint `POST /api/toolbot` takes `{"tool":"pulse-cloud","input":{"case":"workshop"}}`. Use the local owner process only. The CLI accepts JSON, a UTF-8 `@file` or `-` for stdin. In PowerShell use a file for non-ASCII content.

```powershell
python -m vox --home .local/workshop toolbot pulse
python -m vox --home .local/workshop toolbot pulse-import '@sample/pulse.json'
python -m vox --home .local/workshop toolbot pulse-cloud '@draw.json'
```

Example `draw.json` for the [invented fixture](../sample/pulse.json) follows.

```json
{"case":"workshop","mode":"distinct","group":"east","against":"west","order":"threads","min":1,"take":30,"manifest":true}
```

| Tool | Inputs and result |
| --- | --- |
| `pulse` | Read cases, groups and windows, source records, saved items, professional contributors and role vocabulary. The case spec can contain short licensed anchors. Treat it as local data. |
| `pulse-cloud` | Supply `case`. Modes are `frequency`, `distinct`, `momentum` and `concepts`. Optional `group`, `period`, `against`, `prior`, `order` (`time`, `top`, `threads`), `limit` per side, `dedupe` (0 or 1), comma-separated `threads`, `match` in the original and `translated` in cached readings. Lexical filters are `kind` (all, word, phrase), `language`, `termFilter`, `min` pooled document count and `take` up to 1,000. Use `manifest=true` to obtain selected IDs. Pass both groups explicitly for momentum, even when identical. |
| `pulse-term` | Repeat the exact draw and add `term` from a result ID. `offset` pages through 15 matched records at a time. `anchor` prioritizes a specific in-frame piece. Each hit carries `body`, `spans`, credit, source link and recorded date. Keep `selected` and `reference` separate. `cells` counts the archive before filters and deduplication. |
| `pulse-export` | Send a draw for `vox.pulse/1` results and source manifest. Use `kind=lexicon` alone for personal entries. Measurement files omit passage bodies and theme quotations. Term labels can still contain sensitive information. |
| `pulse-audio` | `term` is an English dictionary key whose entry has `audio=true`. Returns local base64 WAV. Identify the synthetic source. |
| `pulse-profile` | Supply an existing professional speaker `id` to read attributed role claims. |
| `pulse-import` | Send one complete snapshot as below. An exact rerun is idempotent. Changed content needs a new ID. |
| `pulse-reading` | `case`, `piece`, `task` and `reading` add an externally supplied, anchored interpretation to the cache. Repeating a request returns a hit. Reading revisions do not rewrite the original text. |
| `pulse-save` | Supply a term request including the visible page, selected `piece`, optional `note` and `type` (word, phrase, concept or grammar). Same case, occurrence, term and kind are idempotent. |
| `pulse-promote` | Use the term inputs and `piece` with `study`, `headline`, `note` and optional `tags`. Review permissions first. Owner records require `permission=true`. Returns the statement ID. Earlier imports remain linked. A canonical URL already in the Newsroom retains its original dispatch. Fixtures are prohibited. |
| `pulse-widget` | Send `study` ID, current `revision`, `title` and `settings` containing the draw. Optional display settings are `display` (original or english), `layout` (cloud or table) and `palette` (tide, orchard or ink). Read the Study revision from `workspace`. This appends a new widget with an optimistic revision check. |
| `pulse-role` | Use `speaker` ID, `role` from the vocabulary, `detail`, `source` URL, `attribution`, `asof` date and `uncertainty`. Optional `start` and `end` are ISO days. Use a former role if an appointment ended. Do not manufacture dates or profile anonymous commenters. |

For a map, attach the promoted statement as a candidate citation in the usual [Vox workflow](AGENTS.md). For an investigation use [Observatory operations](OBSERVATORY.md) to save a research question with `statements`, rival hypotheses, variables, data gaps, tests and optional map threads. Check aggregate series, units and coverage before authorizing a local Econoland run. Never substitute comment counts for population statistics.

## Snapshot and reader contracts

The fixture demonstrates an import. Required snapshot fields are `id`, `fixture`, `title`, `scope`, `prompt`, `unit`, `selection`, `gaps`, `groups`, `periods`, `top` and `items`. Keep IDs short, ASCII and stable. Each period gives `label`, `start` and exclusive `end` ISO dates. Record the original query, acquisition times, pagination, ranking, thread eligibility, truncation, omitted records and any transformations. `requests` can contain sanitized request receipts. Strip all credentials. Set `top=false` when independent scores are unavailable. Optional `phrases` supplies up to 120 exact compounds. The local HTTP limit is 12 MB per request and the importer accepts up to 25,000 records.

Each item has `id`, `community`, `period`, base `lang` (use `yue` for Cantonese), `thread`, `published` (UTC timestamp or ISO day), `body` in the original language, nonnegative integer `score` where applicable and `meta`. Include `source` registry ID, `url`, `topic`, `rights`, `credit`, `fetched`, and where applicable `license`, `creditUrl` and `changes`. Registry origin and rights must match. For an independently authorized local work use `source="owner"` and `permission="Authorized local analysis"`. An attestation cannot grant rights. Use `fixture=true` and `source="fixture"` only for invented records. Verify the scope and license manually even when validation succeeds.

A reviewed `meta.stance` of `agrees` or `disagrees` needs both `stanceTarget` and `reviewer`. Use `unclear` or leave unreviewed when appropriate. Themes in `concepts` require a unique ID, label, model, summary and exact `evidence` entries with piece `id` and `quote`. A `lexicon` entry keyed by normalized form supplies `id` (term ID), `piece`, `span`, `model`, `literal`, `meaning`, `related` and `uncertainty`. Validate on a disposable copy first. Obtain stable term IDs through a cloud, or `lexical.ident(lang, form, unit)`. Context must cite the original.

Use [reading.py](../vox/reading.py) for provider callbacks. `investigate` accepts explicitly supplied (model, callback) pairs. Optional discovery produces a translation, important items trigger direct extraction and important or flagged items can trigger verification. Every callback receives the original. No default provider is configured. A provider result includes `text` and `evidence` triples of start, end and exact text. A stored response in `readings[task]` or `pulse-reading` uses `model`, `prompt` version, `basis`, `text` and a verbatim `span`. It uses the first exact occurrence. Use the callback interface if an offset must disambiguate repeated text. Optional `entities` contains accepted spelling lists per expected entity. `uncertain` preserves review needs.

Cache keys include the original, language, source, task, model, prompt, supplied context, entity set and relevant settings. Imported responses also include an edition digest. Tasks are translation, extraction, context and verification. Compare names, numbers, dates, calendar, negation, idioms and source echo manually. Flags are conservative and incomplete. A clean result or agreement between providers does not validate a claim. Live inference needs separate authorization.

## Personal exchange and future readers

The [Gengo architecture](https://github.com/kurthellis/gengo/blob/134284435db4958fa3d6a27f24ffa9b967810d3f/docs/ARCHITECTURE.md) separates a learning item from its evolving state. `vox.gengo/1` is a proposed UTF-8 interchange, not an installed Gengo sync. Exported `items` retain stable ID, `term_id`, item type, surface, normalized lemma candidate, language, optional reading and resource, note, provisional interpretation, time and `learning_state=null`. Preserve source URL, credit, rights and language. `origin.revision` hashes the JSON-encoded cleaned text using SHA-256. `origin.utf8` and `origin.codepoints` give zero-based half-open byte and scalar ranges in that cleaned text. They do not index a raw HTML page. For a concept the surface is the cited excerpt. The destination should verify the source hash, recheck span and grapheme boundaries, offer a reading or sense choice and initialize learning state itself. Do not silently import guesses or publish saved text.

A future Textland reader can consume `vox.pulse/1`, key by snapshot digest, engine, term ID and sample settings, and render its own original or English labels. Resolve a selection through `pulse-term` only with authorized local access. Preserve the measure, direction, denominators, missing-label marker and separation of themes. No Gengo or Textland process, repository change or shared database is required.
