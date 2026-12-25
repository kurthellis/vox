# Historical journeys

A journey is one argued route through places and periods. It answers a question with a map that changes with the period, a chronology, credited plates, figures, people, words in their original languages and passages from the sources. It is a Study like any other: every part is a widget that can be moved, resized or removed, and the essay, the figures, the biographies and the expressions it uses are ordinary records of [Language and Culture](LANGUAGE.md) and [Biography](BIOGRAPHY.md).

## Viewing guide

1. **Open one.** Choose **Journeys** in the sidebar, or the Study by name.
2. **Choose a period.** The row above the map lists the periods of the journey. Places and routes outside the period fade, the circles take the size of the population recorded for that period, and the chronology, the comparison table and the note beside the map change with it.
3. **Select a place.** The panel beside the map becomes its dossier: what it was, the population figures recorded for it, what happened there, passages written about it, and the people, figures, words and plates connected to it. Every one of those opens its own record.
4. **Select a route.** The panel shows its length, the time it took where a source says, and whether its line is documented or schematic.
5. **Read the chronology.** Each event names its place and its source. Selecting the place moves the map to it.
6. **Look at the plates.** Each plate opens with what it shows, when it was made, where it is held and under which licence. A plate made long after the scene says so.
7. **Compare places.** The table sets the largest figure recorded for each place in each period side by side, with the kind of figure marked.

## The six journeys of VOX-018

Each is a saved Study of the same name. The research behind them, with every source and licence, is in [research/VOX-018.md](research/VOX-018.md).

| Journey | Question | Years |
|---|---|---|
| The Monsoon Exchange | Who ran the trade of the Indian Ocean, and did the Portuguese change it? | 30 BCE–1650 |
| The Paper Road | How did a cheap writing surface travel from Han China to Mainz, and what did it make possible on the way? | 100–1500 |
| The Canal and the Throne | Why did China's rulers spend thirteen centuries moving grain north by canal when the sea was cheaper? | 584–1912 |
| A Mountain of Silver | Where did the silver of Potosí go, and what did it change on the way? | 1545–1825 |
| The Forge on the Lakes | Why did the world's largest steel region form around the Great Lakes, and why did its cities empty while its mills kept pouring? | 1850–2020 |
| The City at the Strait | Why has one site held a great city for 1,700 years, under two empires and a republic? | 330–2020 |

## The six journeys of VOX-019

Economic history, researched for [Historical Economics](ECONOMICS.md). The research record is [research/VOX-019.md](research/VOX-019.md).

| Journey | Question | Years |
|---|---|---|
| The Price of Rome | What did it cost to feed, house and defend the Roman Empire, and who paid? | 170 BCE–350 |
| The First Commercial Revolution | Did Song China make a modern economy, and why did it not last? | 960–1300 |
| The Economy of the Caliphate | What did the richest government of its age live on, and why did the money run out? | 636–1099 |
| The Merchant Republics | How did a few trading cities turn merchants' money into public power, and who paid for it? | 1100–1530 |
| The Age of Coal | Britain learned to burn a buried forest. Whose life did it improve, and when? | 1560–1914 |
| The Transformation of Japan | How much of modern Japan was built after 1868, and how much was already there? | 1600–1914 |

The journeys are research data in the owner's library, loaded through the tools below. They are not part of the application and their pictures are not in this repository.

## Four kinds of figure

| Mark | Kind | What it is |
|---|---|---|
| ● | Census or measured | An enumeration, or a modern statistic |
| ◆ | Register of the time | An administrative record: tax households, customs books, a draft roll. It counts what the office counted |
| ○ | Modern estimate | A scholar's reconstruction. The scholar is named, and a range is shown when one is given |
| △ | Contemporary claim | A number asserted by a writer of the time. It may be rhetoric |

Figures are never joined into a line unless the source is a series. Two estimates of the same city by two scholars stay two figures.

## What a line on the map means

A route joins its recorded stopping places. **Schematic** means the line between them is drawn for the eye and does not trace the track that was sailed or walked. **Documented stages** means the stopping places are recorded in a source. **Surveyed** means the line follows a mapped course. Coastlines, rivers and country outlines are today's; the map says so. A region is drawn only with a statement of how certain its outline is.

## Records and tools

Schema 11 adds two tables and rewrites none: `journey` and `plate`. Pictures are files in `media/plates` beside the database.

| Read | Returns |
|---|---|
| `journeys` | Every journey with its question, its span and the Studies that show it |
| `journey` | One journey, with the names of every person, figure, expression, essay and plate it links to |
| `plate`, `plates` | One credited image record, or those of a journey |

`journey-import` accepts a `vox.journey/1` package with `evidence`, `plates` and `journeys`. Without `"apply": true` it only reports problems. A fictional package is in [sample/journey.json](../sample/journey.json). The whole package is refused when:

* a plate has no open licence (public domain, CC0, CC BY, CC BY-SA, or "no known restrictions"), no credit or no holding page, or is a later representation or a reconstruction that does not say how much later it was made;
* a picture is not a JPEG of at most 6 MB;
* a place, a route, an event or a region cites no evidence, or cites a source the package does not supply;
* a population figure does not say whether it is a census, a register, measured, an estimate or a claim, or an estimate or claim does not name who made it, or a range does not contain its figure;
* a route does not say whether its line is documented, surveyed or schematic, or stops at a place the journey does not have;
* a passage has no original wording, language or source, or a translation does not name its translator;
* a person, figure, expression, essay or plate is named and not found.

A journey gives one map position in `view`. It may also name up to six more in `frames`, for example `"frames": {"city": {"center": [28.97, 41.02], "zoom": 11.4, "plain": true}}`. A Study widget shows a frame when its **Map frame** setting names it, so one Study can show a city and its supply routes side by side. A library layer with a `from` year is drawn only when a period that reaches that year is chosen, and never in a `plain` frame. `"period": "auto"` asks a dated layer, such as country outlines of 1886 to 2019, for the middle year of the chosen period.

Load in this order: plates (a package with `plates` only), then people (`kb-import`), then figures, expressions and essays (`lang-import`), then the journeys. An essay shows a plate with `[[plate:id]]` alone in a paragraph, or links to it with `[[plate:id|words]]`.

```powershell
python -m vox toolbot journey-import "@sample/journey.json"
python -m vox toolbot journeys "{}"
python -m vox toolbot journey "{\"id\":\"narrow-sea\"}"
```

## Figures with ranges and old dates

Charts of [Language and Culture](LANGUAGE.md) figures now accept years before 1000 and before the common era (`"t": "742"`, `"t": "-150"`), a `lo` and `hi` on a point, and `basis` and `by` to say what kind of figure it is and who made it. An estimate or a claim is drawn as a hollow dot. A run of ranges is drawn as a band. `"scale": "log"` asks for a logarithmic axis, `"marks": [{"t": "1498", "label": "da Gama"}]` adds dated notes, and `"join": "none"` leaves separate estimates unjoined.

## Limits

A journey is a reading of its sources by a named author. The people of the past whose numbers it reports left no say in how they were counted. Translations made for this application are marked as such and have had no specialist review.
