# Handoff

For the owner, and for whoever installs or continues this work.

## State on 26 December 2026

| | |
|---|---|
| Release | Vox 1.21.0, SQLite schema 14 |
| Branch | `feature/vox-021-institutions-and-power`, built on `3e04738` |
| Installed | **Not yet.** The installed Vox is 1.20.0 |
| `main` | Unchanged |

Vox was running when this was finished, and another session had started it. Installing needs Vox to be stopped for about three minutes, and that is for the owner to decide.

## Install

1. In Omni, stop Vox. Leave Econoland and Scriptorium as they are.
2. Double-click `C:\ESL\Development\Other\vox\vox-021-lab\Install VOX-021.cmd`.
3. When it says INSTALLED, open Vox in Omni and choose **Institutions** on the left.

The installer refuses to start while Vox is running. It backs up the library first, checks the backup, updates the code, adds five tables, loads 58 institutions and eight Studies, and then compares every earlier row with the backup. It can be run again safely. It was rehearsed from beginning to end on copies.

It does not move `main` on GitHub. After a successful installation, push `main` from the installed checkout.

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
- The full research package with its citations: stored in the library under `research/VOX-021` at installation, and in `vox-021-lab/pack` until then. It is not in this public repository. The [catalogue](INSTITUTIONAL-CATALOGUE.md) and the [findings](INSTITUTIONAL-FINDINGS.md) are.
- Changes that other applications could make: [partner handoff](../handoff/VOX-021-PARTNERS.md). None has been applied.

## Next

1. Read the findings and correct what is wrong. A specialist on any one family would help most.
2. Replace Wikipedia as the source for office holders and figures where a register exists.
3. Add institutions from Africa, South Asia and the Americas. The present choice leans to Europe, China and Japan.
4. Join the two *Bank of England* records in Biography, after checking which Studies use them.
