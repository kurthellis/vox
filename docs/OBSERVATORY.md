# The Intelligence Observatory

Open **Observatory** from the sidebar. The opening page is still **Newsroom**. Vox keeps the research question, dated evidence, readings and links. Econoland holds the inputs, analytical recipes, Study and complete calculation results. Either application works independently.

## Follow a claim

1. Open a statement in a Study, map or the source library. Read the highlighted words, surrounding passage where available, attribution, caveat and original source. A saved excerpt may be only a few words.
2. Choose **Ask a question**. Give it a title, distinguish competing explanations on separate lines and describe the mechanism. **Connect to argument maps** links a question to one or more explanations at a particular map revision. A claim can stay qualitative indefinitely.
3. Expand **Study design**. Define the unit of observation, period, frequency, eligibility, comparison, assumptions and possible confounders. Describe what evidence would change the reading. Record missing data and unresolved questions even if a first test is possible.
4. In **Variables and laboratory tests**, enter a measurement definition or look up a series already held by the local Econoland installation. Check its units, frequency, coverage and whether it is synthetic. **Add test** selects the instrument. Type ordered, comma-separated IDs or use the listed variables. Write the expected comparison before viewing results. Save the revision.
5. Choose **Run in Econoland** to explicitly create a local Investigation and Study, or use the portable instructions below. There is no scheduled execution or external provider. A saved plan remains available if the laboratory is offline. This action uses the installed Econoland owner home even if Vox itself uses a custom home. For test homes use the portable operator with an explicit path.
6. Inspect the returned estimates, sample, cautions, uncertainties, vintage and limitations. **Open Study in Econoland** targets the existing Composer on loopback port 9035. Start Econoland from Omni first. If the port changes, search by the Study title or ID. The live Study can reflect newer data. The return preserves the run as measured.
7. **Append interpretation** records support, qualification, disagreement, context, rejection or an inconclusive reading. To change the question's status or conclusion choose **Revise question**. Each change needs a reason. Reviews belong to the run and carry their own dates. They never change its figures.
8. The original map shows the linked return. A discovery can point to the same question through a shared source or an existing relevance match with strength at least three. This is a reading suggestion only. Use **Connect to a map** to place a passage in the argument, then **Add to question** on that evidence to explain the update. The earlier evidence, readings and results stay accessible in revision history.

An editorial change can reuse the existing run. Matching tests, measurement inventory, population, period and frequency identify a reusable result. For new underlying observations, save a new revision, use **Refresh data** and explicitly request a new vintage. Repeated submission of the same plan uses the existing return. No cache can determine on its own whether two populations are intellectually comparable.

## Forecasts

Choose **Track prediction** on a passage. Keep the exact stored quotation separate from the operational definition. Specify the speaker's direction, conditions, horizon, data and criteria. The original attribution and publication string come from the source. Unknown times remain unknown. Mark retrospective selections, including cases picked with knowledge of outcomes. For prospective entry, give an unexpired date and an unresolved status. Once recorded, the prospective terms are fixed. Record a new version of a speaker's claim as a separate forecast and mark the old one revised with its reference.

Use **ambiguous** if the event or horizon cannot be fixed, **insufficient evidence** for missing observations and **trigger not satisfied** if a condition failed. Document a resolution, revision or failed condition with evidence and a reference. No expiry silently resolves a case. The journal records the outcome in words. It does not rank speakers. Record a probability only if the cited percentage actually expresses event probability. A rate, a quantity, a projected share or words like “likely” do not qualify. The current form supports an explicit percentage confirmed by the reviewer. There is no automatic scoring of qualitative, conditional or selectively sampled statements.

## Local contracts

`python -m vox toolbot help` and `GET /api/toolbot` list operations. Use `python -m vox toolbot NAME @input.json` or pass `-` for JSON stdin. The HTTP equivalent is a JSON POST to `/api/toolbot` with `{"tool":"observatory","input":{"kind":"forecast"}}`. The browser also uses direct GET and JSON POST routes under `/api/`. All are local to this user.

| Operation | Payload and result |
| --- | --- |
| `observatory` | Optional `kind`, `q` title substring and `offset`. Up to 40 summary rows, totals, vocabularies and map thread choices. |
| `research` | `id` and optional `revision`. Returns the document, cited evidence, recent 120 revisions, up to 60 returns at or before that plan version, and a reuse pointer. Older known revisions remain addressable. |
| `research-save` | Title and one to 30 statement IDs in `statements`. Send the current document with its `id`, `revision` and `reason` to append. Stale writes fail. `kind` is `question` or `forecast`. |
| `research-links` | Supply one of `map`, `statement` or Newsroom `item`. Returns up to 60 related summaries. |
| `lab-search` | `q`. An explicit local lookup of up to 24 series through Canvas. No acquisition. |
| `research-plan` | `id` and optional `revision`. Include `quotes: true` only where permitted. Returns `vox-research/1`. |
| `lab-run` | `id`, `revision` and `confirmed: true`. Set `new_data: true` only on a distinct plan revision for a new data vintage. Returns the saved finding ID. |
| `result-import` | A single `vox-result/1` package for an existing question and revision. An identical replay is idempotent. A conflicting return for the same Investigation and run is rejected. |
| `result` | Finding `id`. Returns the immutable package and reviews. Use `file=1` for the package alone. |
| `result-review` | Finding `id`, current review count as `revision`, `verdict` and required `note`. Appends a dated interpretation. |

A minimal qualitative record needs only `{"title":"Where does verification take time?","statements":["REPLACE_WITH_A_STATEMENT_ID"],"status":"qualitative"}`. The test below is a specification template. Replace the IDs with compatible local holdings. The first column is the predictor and the last is the response for OLS.

```json
{
  "method": "association",
  "display": "heatmap",
  "title": "Compare weekly changes in two measured series",
  "description": "Inspect co-movement after matching common periods. Check the original units and seasonality.",
  "items": ["SERIES_A", "SERIES_B"],
  "params": {"metric": "spearman"},
  "from": "2020-01-01",
  "to": "2024-12-31"
}
```

## Portable operator

Save a **Research package**. It carries the question, hypotheses, measurements, missing data, proposed tests and cited source locators. Private notebook text and quotation fields are omitted by default. Descriptions, qualifications and source URLs can still be sensitive. Keep files local or review their full contents and rights first.

From the Vox checkout use a Python environment that already imports Econoland, with an explicit Econoland data home. A source checkout may need its `src` directory on `PYTHONPATH`. Choose a fresh result filename.

```text
python vox/laboratory.py --home PATH_TO_ECONOLAND_HOME --plan plan.json --output returned.json
```

Open the same question in Vox and choose **Import result**. If an input is missing, first import it in Econoland using its existing reviewed dataset recipe, then save the resulting IDs on the Vox question. The operator accepts named analytical methods and series, never a script or file upload embedded in the plan. The optional operator can also use locally prepared numeric tables through `run_plan(pack, home, materials)`. Only trusted local code supplies `materials`. The browser never calls this path with data tables.

The installed Windows shortcut uses `%LOCALAPPDATA%/Econoland/installation.json`, the registered checkout's virtual environment and its existing owner layout. The bridge has no module-level Econoland dependency. `vox-econoland/1` calls Investigation records, `publish_series` for explicitly prepared tables and Canvas `econoland.widget/3` resolution. A run stores the plan, operator copy, Study specification, raw per-test responses and result package inside its own Investigation. `runs/analysis-1/run.json` identifies code, inputs and outputs. If interrupted, inspect that directory before retrying. The adapter refuses to overwrite an incomplete run. Recover a completed `data/return.json` by importing it, or save a new revision after correcting the cause. The apps have independent transactions and backups.

The local test surface includes series comparisons, distributions, Pearson and Spearman correlations, linear regression, trailing statistics, rolling correlations and calendar lead-lag profiles. See the existing Econoland instrument guide for accepted parameters. A bar comparison takes the latest common cross-section. A table retains periods. Rolling and offset methods require suitable calendar support. A positive lag places the first series earlier. Do not fill missing events to obtain an interval or infer causality from co-movement.

## Provenance and limits

The plan carries a SHA-256 digest of its question object encoded as UTF-8 sorted-key compact JSON. Citation IDs are part of the question. Source references are frozen at the revision. Optional excerpt text is outside the plan hash. Keep the original JSON representation for reproducibility. The finding carries identifiers, plan revision, code identity, run digest, datasets, versions, series, filters, transformations, raw result digests, sample sizes, summaries and laboratory warnings. A summary can show endpoints only. Inspect the original Study and dated run files for all rows.

Imports check the plan digest, ordered tests, required provenance, finite estimates and interval ordering. These checks do not authenticate an outside author or prove that their calculations are correct. Import only a trusted local return. Packages are limited to 1,500,000 bytes. Each plan supports up to 10 explanations, 16 map links, 28 variables and 16 tests with at most six series each. The adapter returns up to 48 metrics per test. The standard Vox backup includes the journal and returned summaries. Preserve Econoland separately for raw inputs, analytical outputs and Studies.
