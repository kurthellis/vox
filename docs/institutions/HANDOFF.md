# Handoff

For the owner, and for whoever installs or continues this work.

## State on 27 December 2026

| | |
|---|---|
| Release | Vox 1.21.0, SQLite schema 14 |
| Installed | **Yes**, with the owner's approval. Program code as in `934ddd6`; later commits change documents only |
| `main` | Holds this release |
| Before | 1.20.0, `3e04738`, schema 13 |

[Release note](RELEASE-NOTE.md) · [what was checked on the installed Vox](VERIFICATION.md#the-installed-vox-27-december-2026)

In Omni, open Vox and choose **Institutions** on the left. Econoland and Scriptorium must be open for their series and passages.

## Try it

1. Open **Institutions**, then *Roman Senate*.
2. *Structure*, and move the year from 60 BCE to 60 CE.
3. *People*, choose Cicero, and return from Biography through *Offices and roles*.
4. *East India Company*, then *Places*. Choose Kolkata to go to Cartography.
5. *Time*, for what changed and when.
6. *Economy*, and open the series read from Econoland.
7. *Relations*, then *Two steps*.
8. *Compare* two central banks, and read what is refused.
9. *Ideas and texts* in *Athenian democracy*, for a passage from Scriptorium.
10. The Study *The Institutions of Money*.

## Go back

Stop Vox. In the backup folder of the library, copy `before-VOX-021.sqlite3` over `vox.sqlite3`. Set the installed checkout to `3e04738`. Do both together, because version 1.20.0 does not open a schema 14 library. Anything written in Vox after the installation is lost by going back.

The backup is on the same disk as the library. It does not protect against the loss of that disk.

## Where things are

- Code and documents: this branch.
- The full research package with its citations: stored in the library under `research/VOX-021` (`institutions.json`, which includes the amounts, and `essays.json`). The scripts that built it are kept in `vox-021-lab/pack`. It is not in this public repository. The [catalogue](INSTITUTIONAL-CATALOGUE.md) and the [findings](INSTITUTIONAL-FINDINGS.md) are.
- Changes that other applications could make: [partner handoff](../handoff/VOX-021-PARTNERS.md). None has been applied.

## Next

1. Read the findings and correct what is wrong. A specialist on any one family would help most.
2. Replace Wikipedia as the source for office holders and figures where a register exists.
3. Add institutions from Africa, South Asia and the Americas. The present choice leans to Europe, China and Japan.
4. Join the two *Bank of England* records in Biography, after checking which Studies use them.
