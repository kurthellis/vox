# Handoff: links back to the Institutions program

For whoever next works on Econoland, Scriptorium or Omni. Vox 1.21.0 works without these changes. Nothing here has been applied to another application.

## What Vox already answers

`GET /api/atlas-context` now returns institutions too. The two calls are the ones described in the [previous handoff](VOX-020-PARTNERS.md):

```
GET /api/atlas-context?app=scriptorium&ref=dutiesen:Duties.1.150
GET /api/atlas-context?app=econoland&ref=JPN
```

An institution has `node` beginning with `inst:` and `open` beginning with `/#inst=`. A partner that shows these answers needs no new code for institutions.

## Scriptorium

In the *Connections* tab of a passage, list the items of `atlas-context` for the passage key. Fifteen passages are linked from institutions, among them Thucydides 2.37 and 2.65, 1 Maccabees 8:15–16, Analects 13.2 and Hobbes, Leviathan 22.29–30.

## Econoland

On a country page, list the items of `atlas-context` for the three-letter code. The still open wish from the previous handoff, an address that opens a chart at given settings, would also let the *Economy* tab open the same chart in Econoland.

Nothing was read from or written to the ECONO-DISCOVERY-001 branch.

## Omni

No change is needed. The start command and port are the same.
