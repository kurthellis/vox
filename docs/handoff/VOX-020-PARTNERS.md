# Handoff: links back to Vox

For whoever next works on Econoland or Scriptorium. Vox 1.20.0 already links to both. These changes would complete the round trip. Vox works without them, and nothing here has been applied to either application.

## Shared rule

Ask Omni where Vox runs, on the server side. Read `runtimes.json` in the folder named by `OMNI_STUDIO_SNAPSHOT`, take the row with `app = vox` and `state = ready`, and confirm `GET /api/identity` answers `{"app":"vox"}`. Do not write port 8953 down. Show the link only when that succeeds. `vox/partners.py` in this repository does the same in the other direction.

Then ask Vox what it holds:

```
GET /api/atlas-context?app=scriptorium&ref=politicsen:Politics.1.1258b
GET /api/atlas-context?app=econoland&ref=JPN
```

The answer is `{schema:"vox.atlas/1", items:[{title, label, relation, exact, open}], total}`. `open` is a path on Vox, for example `/#atlas=usury`. An empty list means no link. Vox answers its own page only, so the request must come from the server and not from the browser page.

## Econoland, from `3a4ea57`

1. **Open a comparison at given settings.** `src/econoland/app/composer/composer.js` reads `#history=` and knows `country:`, `findings` and `library`. Add `view:` followed by an `econoland.history/1` question as JSON: `{"items":[…],"display":"histline","params":{…}}`. Pass it to the function that opens a question on the history page. Validate it with the server's existing recipe check before drawing.
2. **Say so.** Add `"links":["view"]` to the answer of `/api/v1/server`.
3. **In Vox.** On a country page, list the items of `atlas-context`.

Vox side, still to do when step 2 exists: carry `links` from the identity through `Partners._look` and `Partners.state`. `toEcon` in `web/histatlas.js` already uses it.

## Scriptorium, from `bff1dc9`

1. **In Vox.** In the *Connections* tab of a passage, list the items of `atlas-context` for the passage key.
2. Nothing is needed for passages, works, ideas or genealogies: Vox uses `#KEY`, `#Library/work/ID`, `#Observatory/idea/ID/0` and `#Observatory/genealogy/ID`. Please treat these four as addresses other applications depend on.

Release 9 is merged and was not running on 25 December 2026. When it is installed, the atlas offers the genealogy of each text journey without any change in Vox. That path has not been tried against a running release 9.

## Checks

* With Vox stopped, both applications look and behave as before.
* A link opens Vox at the named record.
* `python -m unittest tests.test_histatlas` in this repository shows the expected answers.
