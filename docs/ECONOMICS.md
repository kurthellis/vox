# Historical economics

The historical economics instrument keeps prices, wages, taxes, debts, outputs and yields of past societies in the units of their sources, and compares them only through conversions that can be opened and checked. It is one instrument with a workspace, a Study widget and links from every journey, essay and comparison that uses it.

It holds no estimate of the total wealth of an empire and no "value in today's money". Where the sources do not allow a comparison, the comparison is shown as refused, with the reason.

## Viewing guide

1. **Open it.** Choose **Historical Economics** in the sidebar, or a widget of that name in a Study.
2. **Overview.** One row for each society and one column for each subject. A number is a count of observations; an empty cell means that nothing usable was found, which is itself information. Select a cell to list them.
3. **Open an observation.** It shows the quantity as recorded, the source's own words, the date and place it covers, how it was obtained, what it cannot show, the conversions that apply to it and the comparisons that use it.
4. **Compare.** Each comparison answers one question. Every row can be opened to see its working: each observation, each conversion, each number the author supplied and why. Below the rows are what can and what cannot be concluded, and the argument against the comparison.
5. **What a wage bought.** Choose a wage. Every price of the same society in the same money within 60 years is shown in days of that work. No exchange rate is involved.
6. **Threads.** A subject, such as grain or paper, followed through several journeys. Each connection says how the two places are related and whether that is documented, inferred, or only a parallel.
7. **Conversions.** Every measure, coin and exchange used, with its date, source and range.

## How sure is a figure?

| Status | What it is |
|---|---|
| contemporary | A quantity in a document of the time: a contract, a price edict, a private account |
| register | Counted by an office for its own purpose: a tax roll, a customs book |
| measured | A modern measurement, such as the silver in a coin |
| reconstructed | Assembled by a scholar from several records by a stated method |
| estimated | A scholar's judgement of a quantity nobody recorded |
| claim | Asserted by a writer who could not have counted it |
| disputed | Scholars give incompatible figures, and the disagreement is described |

A range is the range its author gives. In a comparison ranges are multiplied through at their extremes, so the result is the widest range the inputs allow. It is not a probability.

## How a comparison works

A comparison is a recipe over observations and conversions. Units are multiplied out like fractions. A recipe whose money or measures do not cancel is refused, so denarii are never divided by pence. Results are worked out when the page is opened and never stored: a corrected observation corrects every comparison that uses it.

Vox adds warnings from the records themselves: observations more than 25 years apart, observations from different places, figures that are estimated, claimed or disputed, a measure whose size is disputed, a conversion recorded for another good or more than a century away.

Each comparison is graded: **like with like**, **with care**, **order of magnitude** or **not comparable**. It also says what it establishes: a measurement, a chronology, a correlation, a plausible mechanism or an established cause.

## Adding to it: `vox.economy/1`

`econ-import` accepts a package. Without `"apply": true` it only reports problems. When one record is refused, nothing is saved. A small fictional package is in [sample/economy.json](../sample/economy.json); load [sample/journey.json](../sample/journey.json) first.

```powershell
python -m vox toolbot econ-import "@sample/economy.json"
python -m vox toolbot econ "{\"society\":\"Borea\"}"
python -m vox toolbot econ-compare "{\"id\":\"narrow-bread\"}"
```

| Section | One record needs |
|---|---|
| `evidence` | The same form as in `vox.knowledge/1`: a URL, title, publisher, licence |
| `facts` | `title`, `society`, `topic`, `item`, `v`, `unit`, `t` (and `end`), `scope`, `status`, `original` (the source's words or figures), `by` (who recorded or estimated it), `method`, `limits`, `evidence`. Optional: `lo` and `hi`, `journey` and `place` |
| `factors` | `from` (one unit), `to`, `v`, `kind` (measure, density, coin, wage year, energy, exchange), `note`, `evidence`. Coins and exchange rates must be dated. Optional: `lo`, `hi`, `item`, `society`, `disputed` |
| `comparisons` | `title`, `question`, `unit`, `method`, `against`, `grade`, `ground`, `can`, `cannot`, `author`, `written`, `rows`. A row has a `label` and either `terms` or `refuse` with the reason |
| `threads` | `title`, `standfirst`, `question`, `author`, `written`, `stops`. A stop names a journey, a date and its evidence; a link names another stop, the relation and how it is supported |

**Units** are names joined by `*` and `/`: `denarius / modius castrensis`, `kg / person * year`. `percent` is a pure number.

**Terms** are multiplied in order:

* `{"fact": "id"}`, or with `"pow": -1` to divide by it;
* `{"factor": "id"}`, used in whichever direction cancels a unit already present;
* `{"n": 250, "unit": "day / year", "why": "…"}` for a number of your own, which needs a reason and is shown as an assumption;
* `{"sum": [{"label": "Grain", "terms": […]}, …]}` for a basket, whose parts must share one unit.

An essay links to a record with `[[fact:id]]`, `[[cmp:id]]` or `[[thread:id]]`. A comparison or a thread alone in a paragraph is drawn in full.

| Read | Returns |
|---|---|
| `econ`, `econ-fact` | Observations by society, subject, item, status or journey; one with everything it touches |
| `econ-factors` | Every conversion |
| `econ-comparisons`, `econ-compare` | Saved comparisons; one worked out step by step |
| `econ-afford` | What one wage buys |
| `econ-derive` | A recipe worked out without saving it |
| `threads`, `thread` | Subjects across journeys |

Schema 12 adds `econ_fact`, `econ_factor`, `econ_comparison` and `thread`. No earlier table is changed.

## Limits

Records of prices and wages survive by accident and mostly from cities, institutions and men. A day's wage says little about people who were not paid by the day: farmers, servants, the enslaved and most women. A comparison between two societies compares what their offices and account books chose to write down.
