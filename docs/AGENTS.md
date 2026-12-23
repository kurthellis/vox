# Extract a source for Vox

For people, institutions, relationships and their evidence use the [`vox.knowledge/1` package](BIOGRAPHY.md) with `kb-import`.

For an intentional Study layout, use [journal-compose](JOURNAL.md) after source review and import.

Use [Public Pulse tools](PULSE-TOOLS.md) for authorized community snapshots, sampling, cached translations, clouds, personal vocabulary and professional role claims. [Review source permissions](SOURCES-PULSE.md) before collecting material. Preserve language, attribution and offsets. Promote a sample as one reported observation and keep community authors separate from professional identities. The shared Toolbot operations work offline.

For queued material, use [the local Newsroom operations](NEWSROOM.md) to inspect the record, acquire a permitted package and review candidate connections. Keep the original URL, supply source rights and specify the inspection level. The queue uses the same vox/1 contract and defers Study placement to review.

Send the following instructions to an external agent with a permitted transcript, the current issue registry and relevant vocabulary from `python -m vox workspace`. Keep private material local unless the owner specifically allows it to leave. No key, provider call or automatic extraction is bundled.

> Return one UTF-8 JSON object using the vox/1 example. Preserve the supplied spelling of speakers and verbatim evidence. Keep the original link, rights, language, publication precision, transcript origin, retrieval date and caveats. Separate statements of fact from evidence that they are true. Write short, specific headlines and explanations. Identify the central arguments first. Read again for overlooked measurements, counterexamples, constraints, qualifications and passing technical details. Keep each meaningful aside as its own statement with minor set to true. Add supporting or conflicting links when warranted. Use the controlled vocabulary. Propose unfamiliar terms in the same tag arrays. Never invent a quote, date, identity, motive, confidence number or review.
>
> Record issue observations only for what a speaker actually says in a cited span. Use the exact proposition, scope, version and ordinal anchors supplied. Zero requires express neutrality or a mixed view allowed by the rubric. Preserve the condition, attribution or ambiguity with an unscored status. Quoting someone else does not express the narrator's position. Topic absence requires no observation. Do not infer views from occupation, affiliation or other opinions. Use abstain when you cannot classify a relevant utterance. Finish by checking all quotes and cross-references.

Start with [the fictional copyable template](../sample/template.json). The Study import dialog also offers a copy button and a [real two-passage package](../sample/turn.json). In the app these are served at `/template` and `/example`.

## Contract

* Use `schema: "vox/1"`. The package is one source. IDs within passages and statements are local to it. Optional `studies` is a list of existing Study IDs. The UI assigns the selected destination. Pass `method` as text identifying the actual method and version, if known.
* `source` requires a title. Supply `url`, `author` or channel, `category`, `published`, `retrieved`, `origin`, `language`, `rights`, `availability`, `synopsis` and `tags` when available. Use null for missing dates, YYYY-MM-DD for a known day or an ISO timestamp with an offset. Source URL alone saves metadata. No site scraping.
* Supply `transcript` and/or ordered `passages` with id, text, speaker and optional speaker_id, start_ms, end_ms, uncertain and tags. For a complete transcript, each passage must occur in sequence in the text. Without it, Vox joins the excerpts with line breaks. Clearly describe omissions in availability. Milliseconds are integers from media start. Do not make up times. Only reuse a speaker_id after checking identity. Otherwise names remain local to that source. Context accepts role, organization and evidence URL documenting public professional context. Omit undocumented fields. Set uncertain for ASR or speaker doubts. Untagged text, MD, SRT and VTT use the same ingestion service. Plain text uses one passage per nonempty line. Parsed speaker labels are provisional.
* Each statement has id, passage, headline, explanation, kind, tags and optional minor, caveat, quote, offset, observations and links. Omitting quote cites the whole passage. A quote must be an exact substring. Offset counts Unicode code points from zero in that passage, defaulting to the first match. Link with `{"relation":"qualifies","to":"s1"}` within this package. Allowed relations are supports, contradicts, qualifies, corrects and related.
* Kinds are unclassified, reported observation, sourced fact claim, firsthand account, inference, speculation, forecast, recommendation, correction and argument. A sourced fact claim is still an attribution. Keep competing accounts and corrections visible. Passages without a statement remain searchable as verbatim records.
* Put observations under the relevant statement. Each needs issue ID in `issue`, integer `version`, `status`, `score` and a supported `rationale`. Optional proposition is the speaker's extracted proposition. Otherwise the registry question is used. Add `qualifier` for scope, required for conditional. Record a single point per issue per utterance. Use separate passages for independent points. Only expressed accepts an integer score from −2 to +2. Conditional, ambiguous, sarcastic (use `sarcasm`), quoted, contradiction, unknown and abstain are unscored with null. Do not send a competing source, speaker, quote or reference.
* Normalization accepts fenced JSON, omitted schema as v1, claims for statements, passage_id, type, summary, observation as an object, issue_id, rubric_version, ordinal, conditions, signed integer strings, underscore-separated kinds and comma-separated tags. Unknown fields remain in original intake. Check previews for misspellings or unexpected omissions. Human review is necessary to verify meaning, factual accuracy and external authenticity. A syntactically valid package can be wrong.

## Validate, then commit

```powershell
python -m vox preview sample/turn.json
python -m vox import sample/turn.json --study macro
python -m vox search "rate cuts" --issue tight
python -m vox export --study macro --format csv --out observations.csv
```

Preview runs the actual validators inside a rolled-back transaction. Repeating the same normalized transcript and attribution sequence links the existing source without rewriting evidence or replacing editorial decisions. Changed analyses of an existing source belong in Add statement or Review or correct. A site may syndicate text with different introductions or captions, so inspect near-duplicates manually. The live import dialog shows up to six passage previews. Imported observations start as candidates. Explicit review appends a successor. An agent cannot mark itself reviewed through the import package.

## Interpret a claim in a map

Reuse the canonical statement ID returned by search. A shared topic suggests a lead. Read both endpoints before recording a relationship. Distinguish what the contributor actually said from the researcher's interpretation of why it matters. State the uncertainty, date precision and scope. Use candidate status for automated readings. Only the owner should mark a reading reviewed. Keep private notes in the notebook field.

See [mapping operations and the export contract](MAPPING.md) for definitions, links, dimensions, revision checks and filters. The ordinary source import contract stays at `vox/1`.

## Endpoints

Serve on 127.0.0.1 and use JSON requests. GET /api/workspace contains studies, issues, tags and people with identity keys. GET /api/search accepts q, study, source, tag, issue, version, review, status, category, person, organization, kind, after, before, limit and offset. Combine filters by intersection. GET /api/statement?id=… returns the highlighted span, neighboring passages, links and history. GET /api/transcript?source=… and /api/package?source=… expose local originals. GET /api/export?format=json accepts the same filters. POST /api/preview and /api/import take the same object. POST /api/statement adds an owner annotation using a stored passage ID. POST /api/correct takes an observation plus supersedes. POST /api/issue appends the next rubric version. Use /api/history?study=… to inspect revisions. POST /api/study takes a full Study document and its current revision when editing. Send only trusted owner operations to local write endpoints. No remote auth or network sharing is intended.

## From evidence to investigation

See the [Observatory contract](OBSERVATORY.md). Check `research-links` for earlier findings before creating another question. Cite the statement ID, preserve contrary evidence and explain any revision. Distinguish the original assertion from a measured result and from your reading of that result. An imported result stays attached to its exact plan. Reading a file never authorizes acquisition, a new run or sharing. Keep research packages outside Git.
