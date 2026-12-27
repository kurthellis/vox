# Institutions and Power: architecture

For engineers and agents who extend the Institutions Observatory. Vox 1.21.0, database schema 14, contract `vox.institution/1`.

## What it is made of

An institution is a **Biography record with a profile**. Nothing that Vox or a partner already holds is stored again.

| Question | Where the answer lives |
|---|---|
| Who or what is it? Names, people, pictures | `entity` (Biography) |
| Offices, powers, traits, changes, texts, limits | `institution.document` |
| Who may do what to whom? | `institution_tie`, directed, 26 kinds in 5 groups |
| Who held which office, and how were they chosen? | `institution_tenure` |
| Where was it, and in what sense? | `institution_area`: present, jurisdiction, activity, attested, claimed |
| Searchable descriptions such as *collegial* or *chosen by lot* | `institution_trait`, dated |
| Its own amounts | `econ_fact` (Historical Economics) |
| Long series | A recipe, answered live by Econoland |
| Passages | A key, answered live by Scriptorium |
| Wider chronology | Events of the journeys, referred to as `journey\|index`, and Historical Atlas civilizations |
| Places | The shared geographic library, or a journey place |

Migration `vox/014.sql` only adds tables. The code is one module, `vox/institution.py`, one front-end module, `web/inst.js`, and one stylesheet, `web/inst.css`.

## Rules built into the importer

- Every statement has a **basis**: law, record, observed, reported, reconstruction, interpretation, claimed, disputed, unknown. All but *interpretation* and *unknown* need a source.
- Powers sit in six dimensions and are described in words. **There is no score of power**, and none can be computed.
- A statement without years is shown for every year. Anything that did not last the whole life must be dated.
- A place that the gazetteer does not know is listed and not drawn. Coordinates are never guessed.
- A profile is keyed. Importing the same package twice changes nothing. A changed profile replaces its own ties, tenures and areas and leaves the Biography record alone.
- An amount appears in a comparison only beside amounts with the same item and unit.

## Operations for agents

Start with `inst-schema`. It returns the vocabulary, the operations and what the library holds.

| Read | Answers |
|---|---|
| `inst` | Institutions by text, family, trait, power dimension, year, region or person |
| `inst-dossier` | One institution, optionally at a year |
| `inst-network`, `inst-path` | Relations one or two steps out, and the shortest recorded chain |
| `inst-holders` | Office holders in a year, across institutions |
| `inst-people`, `inst-person` | People in several institutions, and one person's offices |
| `inst-places` | Where institutions were, by region, year and mode |
| `inst-compare` | Two to four side by side, with refusals where units differ |

`inst-import` writes. Without `"apply": true` it only reports. With it, the whole package is saved or none of it. A complete small example is `sample/institution.json`.

```
python -m vox toolbot inst-schema
python -m vox toolbot inst-import @sample/institution.json
```

## The front end

`web/inst.js` opens the workspace `#inst=KEY@YEAR`, for example `#inst=roman-senate@-60`, and the tools `#inst=~compare`, `~holders`, `~moved`, `~path` and `~world`. One year governs structure, powers, map, people and relations at once. The widget type is `institution` with nine views. Biography, Cartography and the Atlas show an institution's offices through `openers.institution`.

Structure charts are drawn from the recorded relations between parts. A part without a recorded relation stands alone. No line is invented to make a tidy pyramid.

Maps hide today's country borders, because the library has no reliable borders before 1886.

## Concerns

- `web/inst.js` is loaded with the page like the other instruments. The front end now has many such modules, and loading them on demand would help all of them. That is a separate change.
- Two records named *Bank of England* existed in Biography before this work. The profile is attached to one. They were not merged, because merging touches other Studies.
- Ties are found with an index on both ends. Two steps out is the limit offered. A larger network would need paging and not a graph database.
