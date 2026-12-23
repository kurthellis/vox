# Biography

Biography answers a small set of questions about a person or institution in the library: who this is, where their authority comes from, which institutions shaped them, what they publicly advocate, who supports or criticizes them, and what the evidence for each statement is. It is the first full [research instrument](INSTRUMENTS.md).

## Three ways in

| Presentation | Where | What it shows |
|---|---|---|
| Compact widget | Any Study · **Add widget → Research instruments → Biography** | One record as a card, or a group as a paged list |
| Expanded widget | The **+** control on the widget | Education, career, offices and documented ties, each with its certainty, in place |
| Full workspace | **⤢** on the widget, **Biography** in the sidebar, or **Biography dossier ⤢** from any person, institution, tag or map place | Directory, dossier, relationships, tags, comparison, evidence, notes |

The workspace opens over the Study. **← Back to** the Study, or Escape, returns to the same scroll position, and the address keeps `#bio=<record>` so a dossier can be reopened directly.

## Configure a widget

Open the widget's edit control.

* **One record** · search and choose a person or institution.
* **A group** · leave the record empty and set any of country, tag, search words, or "connected to" another record.
* **Follow selections in this Study** · when on, a place chosen on the Study's map or a bar chosen in a Count widget narrows this widget. Turn it off to keep an independent comparison.
* **Display** · compact or expanded.

The configuration is part of the Study revision. It is saved, restored from history and reopened with the Study.

## The dossier

* **Overview** · narrative summary, why the voice matters, tags, and the main facts.
* **Career and education** · a dated timeline. Undated records are listed separately and are never placed by guesswork.
* **Relationships** · direct documented relationships grouped by type and direction. *Indirect · shared institutions* is loaded only on request and lists people recorded at the same institution. It is labelled as not being a relationship between them: co-membership is not evidence of acquaintance, cooperation or shared belief.
* **Positions** · statements and positions already in the source library for this person.
* **Geography** · each place with the kind of association it documents (birthplace, residence, official jurisdiction, professional location, reported event, territory discussed, institutional seat). **Show on the Study map** adds the place to the open Study.
* **Authority** · separate judgments in words (see below).
* **Evidence** · every source behind the record with its publisher, kind, language, dates and the quoted wording.
* **Notes** · personal research notes. They stay in the local workspace.

Every claim carries one of five labels.

| Label | Meaning |
|---|---|
| Documented | A primary or official record states it |
| Reported | Credible secondary reporting or a reference work states it |
| Interpretation | A reasoned reading; the reasoning is shown |
| Disputed | Sources disagree; the competing account is shown |
| Unknown | Looked for and not established |

## Rules the application enforces

* A documented, reported or disputed claim needs at least one source. An interpretation needs written reasoning.
* Religion, ethnicity, language, culture and intellectual or ideological tradition are recorded only from a cited source with its wording. They cannot be saved as an interpretation. Tags from the *Intellectual traditions* and *Language communities* families follow the same rule: they are kept only on such a sourced claim and reach a record only through it. An import lists the tags it withheld.
* There is no credibility score. Authority is recorded as separate, dated, attributed judgments: professional competence, educational standing, institutional influence, public visibility, subject expertise (with its subject), reliability of particular claims (with its subject) and reputation within a named community. Competing judgments sit side by side.
* A place has coordinates only when a source or the owner supplies them. A place without coordinates stays in the list and is not drawn.
* One person or institution has one record. Regional profiles, directory entries, library speakers and imported packages point to it through a crosswalk. A library speaker matched only by an identical name is shown as an *unreviewed exact-name match* until the owner confirms it.

## Tags and cross-country browsing

Biography uses the library's existing tag tree. A tag applied to a record is the same tag used on statements and Studies. **Tags** in the workspace lists tags in use with record and country counts; opening one shows its records grouped by country and the claims that justify it. The tag dialog elsewhere in Vox links to the same view.

## Compare

**Compare** on up to four dossiers aligns them by dimension. The table shows what is recorded for each; an empty cell means nothing is recorded, not that nothing exists. The records are never combined into a rank.

## Agent contract · `vox.knowledge/1`

Preview, then apply. The same package can be repeated; keys are stable and the import updates in place.

```powershell
python -m vox toolbot kb-import @package.json            # preview, nothing saved
python -m vox toolbot kb-import @package-with-apply.json  # "apply": true
python -m vox toolbot kb-entities "{\"country\":\"Zambia\",\"tag\":\"Central bankers\"}"
python -m vox toolbot kb-entity "{\"id\":\"knowledge:person.example\"}"
```

A fictional package is in [sample/knowledge.json](../sample/knowledge.json).

* `entities` · key → kind (person, institution, movement, work, community), name, native, country, role, summary, significance, aliases, tags, optional `same_as` (`regional:<key>`, `directory:<key>`, `speaker:<key>`) to attach to an existing record.
* `evidence` · key → url, title, publisher, kind, language, published, accessed.
* `claims` · subject, predicate, optional object, value, role, started, ended, period (the source's wording when dates cannot be encoded), certainty, note, tags, evidence (`ref` and verbatim `quote`), places (role, path, level, status, optional lat and lon).
* `appraisals` · entity, dimension, domain, community, judgment, assessor, dated, basis, evidence.

`kb-schema` returns the predicates, dimensions, certainty labels and filters. The preview reports every rejected claim with its reason and saves nothing while any remain. An open question (certainty `unknown`) may name the other side in words; any other relationship needs the related record.

Reads: `kb-schema`, `kb-entities`, `kb-entity`, `kb-network`, `kb-tag`, `kb-tags`, `kb-quant`, `kb-places`, `kb-compare`. Writes: `kb-import`, `kb-entity-save`, `kb-claim`, `kb-claim-remove`, `kb-note`, `kb-appraisal`, `kb-link`, `kb-sync`.

## Research standard for packages

Cite only pages that were opened and read. Quote the supporting sentence in its original language. Prefer official and institutional records in the country's own language, then credible independent reporting. Do not infer identity from a name, appearance, language or place. Do not add a relationship because it would make the graph more interesting. Describe the basis of authority that the sources show for that society.

## Existing data

On first start with this release Vox backs up the database, then builds canonical records from regional profiles, the institution directory and curated speakers. The originals are unchanged and remain the source for regional pages. Legacy relationships without a clear type are kept as *Documented association* with their original wording. Later directory imports run the same step. Nothing is deleted by it.
