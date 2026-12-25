# Historical Atlas

One map and one clock over every historical journey in Vox, with a way out to the applications that hold the numbers and the texts. Vox keeps the maps, chronologies, people and essays. Econoland keeps the economic series and works out comparisons. Scriptorium keeps the texts. The atlas joins them by reference and copies nothing.

## Viewing guide

1. **Open it.** Choose **Historical Atlas** in the sidebar. The address `#atlas=japan@1868` opens a record at a year.
2. **Choose a year.** Drag the slider, use the arrows, or select a point in the chronology below the map. The panel lists what each story records within 5, 25 or 50 years. A story with nothing to say is named as a gap in these journeys, not in history.
3. **Choose a starting point.** A civilization, a place by any of its names, a person, an event, a period, an economic subject, an idea, or a text that moved from one language to another. Search finds *Istanbul*, *Constantinople* and *Byzantium* as one place.
4. **Open a measurement.** The panel reads the series from Econoland when you open it, and shows the unit, the edition, what kind of figure each value is, and Econoland's own warnings. Select a value for its source, limits and what other sources say.
5. **Open a text.** The passage is read from Scriptorium, with the original beside the translation where both exist. **Read on in Scriptorium** opens the same passage there.
6. **Compare over time.** Choose one or two series, countries and years. Econoland answers or refuses, and the reason is shown.
7. **Keep it.** **Add to Study** saves the reference and a short fingerprint of what you saw. When the Study is opened later, Vox reads the source again and says so if it has changed.

If Econoland or Scriptorium is not running, its references stay readable, with a button to try again. An answer read in the last quarter of an hour is shown with the time it was read.

## What the words mean

| Word | Meaning |
|---|---|
| Measures it | The series describes this society |
| Stands in for it | The nearest available record. Its borders or method differ, and the note says how |
| Context only | Useful background that measures something else |
| Written at the time | The text belongs to the period and place |
| Written later | A later account or commentary |
| Same question, no link shown | The texts treat the same question. Nothing here shows that one author knew another |
| Same question, link documented | One text names or quotes the other. The note says where |
| Refused | The comparison would mislead. The reason is given |

Each reference is also marked *documented*, *probable*, *uncertain* or *disputed*.

## Contract: `vox.atlas/1`

`atlas-import` accepts a package. Without `"apply": true` it only reports problems. When one record is refused, nothing is saved. A fictional package is in [sample/atlas.json](../sample/atlas.json); load [sample/journey.json](../sample/journey.json) and [sample/economy.json](../sample/economy.json) first.

```powershell
python -m vox toolbot atlas-import "@sample/atlas.json"
python -m vox toolbot atlas-find "{\"q\":\"istanbul\"}"
python -m vox toolbot atlas-context "{\"app\":\"scriptorium\",\"ref\":\"politicsen:Politics.1.1258b\"}"
```

| Record | What it holds |
|---|---|
| node, `civilization` | `journeys` it covers, `standfirst`, `from`, `to`, names, the society name used in Historical Economics |
| node, `site` | `members`: the places of several journeys that are one place, and on what `basis`. `names` with their years |
| node, `theme` | A `question`, and the threads and comparisons that belong to it |
| node, `crossing` | A text that moved: `start` and `stop` with coordinates, `who` carried it, `from`, `to`, evidence. Must be documented or probable |
| link | `node`, `app`, `kind`, `target`, `relation`, `certainty`, `note`, optional years |

A **link** names a record of the other application by that application's own identifier: a three-letter country, an `econoland.history/1` recipe, or a Scriptorium passage key such as `politicsen:Politics.1.1258b`. A link can start from a node, from `place:journey|key`, `event:journey|number` or `person:key`. Every relation except *measures* and *same* needs a note. Years are whole numbers in historical reckoning: −44 is 44 BCE and there is no year 0.

Vox adds no identifiers for things that already have one. Places keep their journey key and their match in the geographic library, people keep their Biography record, and only what had no shared identity before gets a node.

### Reading

| Operation | Gives |
|---|---|
| `atlas-world` | Everything the map and the clock draw, without texts |
| `atlas-node` | The dossier of one starting point |
| `atlas-find` | Search by any recorded name |
| `atlas-context` | The way back: what the atlas holds about a passage, work, country or indicator of another application |
| `partners` | Which of the two applications runs, and its version |
| `partner-numbers`, `partner-point`, `partner-holdings` | A series, the source of one value, and what can be asked, from Econoland |
| `partner-passage`, `partner-search`, `partner-ideas` | A passage, a word search and the journeys of ideas, from Scriptorium |

The partner operations are read-only by construction: a fixed list of reading operations, on this computer only.

### Finding the other applications

Vox writes no port down. It reads the list of running applications that Omni publishes (`omni.studio-snapshot/1`) and accepts an address only after the application there has said who it is. `/open/econoland?to=…` and `/open/scriptorium?to=…` lead to that address with the given place inside the application, so a saved link still works when a port changes. For tests, `VOX_ECONOLAND` and `VOX_SCRIPTORIUM` name an address; empty means absent.

### Compatibility

| | Works with | Needs a later release |
|---|---|---|
| Econoland | 0.3.0 with `econoland.history/1`: series, sources of values, country pages, Studies | Opening your own comparison at the same settings needs `history=view:` links. Until then the country page opens |
| Scriptorium | 7: passages, search, works | Journeys of ideas need 8. Genealogies and the movement of texts need 9 |

Vox checks the version and says which release is needed.
