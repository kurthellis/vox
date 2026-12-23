# Cartography

Cartography shows where documented things are: people and institutions from Biography, figures for countries and counties, and public records of water, land and infrastructure. The same map works as a Study widget, as a full workspace, and as an opening from a dossier, a tag or a country.

## Viewing guide

1. **Open the workspace.** Choose **Cartography** in the sidebar.
2. **Find a place.** Type a country, province or city in the search field, or select an area on the map. The panel on the right is its dossier.
3. **Read the dossier.** *Overview*, *People and institutions*, *Figures*, *Land and infrastructure* and *Studies*. Every figure shows its own year. When only the country has figures, the dossier says so instead of showing them as the city's.
4. **Go to a person.** Select a name to open the Biography dossier above the map. Close it to return to the same map. In a dossier's Geography tab, **Open in Cartography** goes the other way.
5. **Add layers.** Choose **Library**, search or pick a category, then select a layer. **Covers this view** hides layers from elsewhere. In **Layers**, change visibility, order and opacity. Select a layer's name for its legend, filters, source, dates and limits.
6. **Shade by an indicator.** Under *Indicator* choose a measure for countries, US states and counties or Ohio census tracts. Move the year slider where there is a series. **Ranked list** shows the same values as a table.
7. **Compare.** **Compare** in a dossier aligns two to four places. **Two maps** puts two maps side by side with the same position and different layers or years.
8. **Draw an area.** It lists the records and, on a parcel layer, the parcels inside it.
9. **Save.** **Save map** keeps position, layers, filters, indicator and selection in **Saved maps**, for any Study. It can also update the widget it came from or add one to the open Study.

In a Study, selecting a country on a map also filters the Biography and Quant widgets that follow the Study's selection. Select it again to clear it.

Two Studies show this at work: **Geography of Influence · four countries** and **The Land Observatory · central Ohio**.

## What a mark on the map means

| Colour group | Kind of association | Where it is placed |
|---|---|---|
| Birthplace, residence, professional location, event, territory discussed, jurisdiction | Stated by a claim about the person | At the recorded place |
| Institutional headquarters | Stated by a claim about the institution | At the recorded place |
| Education, employment, office held, affiliation | Stated by a claim linking a person to an institution | At the institution's seat. It is not evidence that the person lived there |

* A record known only by province or country is listed in that dossier and counted there. It is never drawn as a point.
* Records without a place are counted and shown as missing.
* A line between countries counts documented claims that join records of both. It measures neither trade nor influence.
* A place never identifies a person's ethnicity, religion or politics.

## Land, water and terrain

Four kinds of information stay apart, and each layer says which it is.

* **Measured**: a groundwater level at one well on one date, with its unit and datum.
* **Recorded**: a county sale, a zoning district, a driller's log.
* **Modelled**: a soil survey's estimate of a typical seasonal water table, a flood zone, land cover, a vulnerability index.
* **Screening**: values Vox's library computed from public geometry, such as estimated road frontage.

No surface is drawn between wells. A parcel with no estimated frontage may have an easement; one with frontage may lack legal access. Nothing here determines access, title, wetland or flood status, or whether land can be developed. The absence of a record is not an absence of risk. Owner names and mailing addresses are not held.

## Where the data is

Vox reads the shared geographic library at `C:\ESL\Library\Geography` and never writes to it. The library belongs to Omni; Econoland and other applications read the same files. **Library → Contents and storage** lists what it holds. If the folder is missing, recorded places, saved maps and every other instrument still work, and the map says what is unavailable.

Vox itself keeps, in schema 9:

* `place_link`: which canonical place each recorded wording was matched to, how, and how certainly. Statuses are `matched`, `partial` (only a wider area was found), `candidate` (several equally good places), `owner` (your decision) and `unmatched`. The recorded wording is never changed.
* `place_within`: every area that contains a linked place.
* `saved_map` and `saved_map_history`: saved maps and earlier versions.

## Contracts

**`geo.map/1`**, a saved map or a widget's `map`:

```json
{"schema": "geo.map/1", "view": {"center": [28.3, -15.4], "zoom": 5}, "level": "auto", "relief": false,
 "layers": [{"id": "power-plants", "visible": true, "opacity": 0.8, "where": [["mw", ">=", 100]], "period": 2019}],
 "stat": {"indicator": "wdi:NY.GDP.PCAP.PP.CD", "period": "2024"},
 "assoc": {"filter": {"tag": "central-banks"}, "roles": ["seat"]}, "links": true,
 "select": {"type": "region", "value": "iso:ZMB"}, "area": null, "compare": []}
```

Layers are listed from top to bottom. `assoc.filter` is a `vox.query/1` selection.

**`vox.query/1`** has two new terms, so every instrument can be filtered by geography: `region` (a canonical place identifier, or several separated by commas) and `area` (`lon lat,lon lat,…`). `area` matches only records with a town- or site-level place.

**`geo.query/1`** filters an indexed feature table, such as parcels: see the [shared library contract](https://github.com/kurthellis/omni-compute/blob/feature/geo-library-001/docs/geo-library-001/LIBRARY.md).

Tools: `geo-catalog`, `geo-search`, `geo-associations`, `geo-links`, `geo-place`, `geo-compare`, `geo-values`, `geo-feature`, `geo-near`, `geo-maps`, `geo-map`, `geo-unmatched`, `geo-query`, `geo-map-save`, `geo-map-remove`, `geo-link`.

```powershell
python -m vox toolbot geo-search "{\"q\":\"Lusaka\"}"
python -m vox toolbot geo-associations "{\"region\":\"iso:ZMB\"}"
python -m vox toolbot geo-unmatched "{}"     # recorded places that need an owner decision
python -m vox toolbot geo-link "{\"path\":\"Africa > Zambia > Monze\",\"place\":\"gn:…\"}"
```

`/geo/<dataset>/<file>` serves catalogued library files with byte ranges, so a map reads only the tiles in view. Other files in the folder are not reachable.

Links: `#map=` opens the workspace, `#map=iso:ZMB` a dossier and `#map=map_…` a saved map.

## Adding places to research

Record a place on the claim that documents it, as `Continent > Country > Province > City`, with its role, level and status. Leave coordinates out unless the source gives them; the gazetteer supplies the position and the map says so. Cartography links new places the first time they are needed.
