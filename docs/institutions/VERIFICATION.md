# Verification

For the owner and for the next person who works on Vox. What was tested, on what, and what was not. All figures are from 26 December 2026.

## Tested

| What | How | Result |
|---|---|---|
| Engine | 125 unit tests, 13 of them for Institutions | All pass |
| Browser | 11 suites, one of them new (`tests/institution.cjs`) | All pass |
| Earlier behaviour | The 10 earlier suites on the changed code | All pass |
| Migration 13 → 14 | On a fresh copy of the live library | 6 to 8 s, only adds tables |
| Loading the research | One transaction on that copy, then a second time | Second run changes no Study and adds no record |
| Installer | On a copy of the live library and of the installed checkout: refusal while Vox runs, installation, a second run, and the way back | 49 s. No earlier row changed or lost. The way back restores 1.20.0 and its library |
| Quotations | Each of the 2,742 citations carries words from its source. A program looked for those words in the page that was fetched | All found |
| The eight Studies | Opened and scrolled to the end, each part looked at | No empty or waiting part |
| Display | Light, dark, and a width of 390 pixels | Nothing cut off sideways. Every control has a name |
| Real partners | Economic series from Econoland 0.3.0 and passages from Scriptorium 9.0, read through Vox | Work |

The new tests use invented institutions and invented partner applications. They never touch the real library.

The quotation check shows that the words are on the page. It does not show that the page is right, or that we read it well.

## Performance

Headless Chrome with software graphics, on the copy of the real library, on a laptop whose processor was about 70 per cent busy with other work.

| Step | Time |
|---|---|
| Program opened from the list on the left | 0.7 s |
| An institution opened | 0.2–0.4 s |
| Its structure | 0.2 s |
| Relations, one step · two steps | 0.3 s · 0.3 s |
| Year moved with the slider, median · 95th percentile | 115 ms · 133 ms |
| Map with its points | 2.7 s |
| Series from Econoland | 1.0 s |
| Passage from Scriptorium, first time | 2.7 s |
| Person opened in Biography · back to an institution | 0.5 s · 0.3 s |
| One of the new Studies until its essay is shown | 0.8–1.3 s |

These are single runs, apart from the slider, which is 39 steps. The slider redraws the whole dossier at each step. It is usable and not smooth. If dossiers grow much longer, only the visible tab should be redrawn on a delay.

The library grows by about 2 MB. Vox stores no Econoland series and no Scriptorium text.

## Faults found and repaired

* Three wrong statements in the draft texts were found by counting again: which outside body has the most links, how many people crossed between institutions, and which seats equal their reach. The build now stops if a count and its sentence disagree.
* The record of the Chinese examinations was named after the Song but covers 605 to 1905, so the Qing court of 1800 seemed to use a Song institution. It has a new name.
* The Supreme Court and the United States government each appeared twice. A body that several dossiers name now has one record and a description that fits all of them.
* A power recorded only from a source of recent years looked as if it began that year. Such items now say that the year is that of the source.
* Narrow relation maps had an empty box in the middle, comparison headings broke inside words, and two Studies had large gaps.

## Not verified

* **The installed Vox.** Everything above was done on copies. The real installation has not been run.
* **No specialist has reviewed the content.** Two hundred and sixty of the 491 sources are Wikipedia articles, used mostly for dates, office holders and figures.
* Whether the summaries are fair. One model wrote them, and the same model checked them.
* Some moments are thin. Years with few offices or powers on record include the tribunate around 403 BCE, the examinations before the Song, Mitsui at both ends, Volkswagen in 1941, the East India Company after 1858 and the early centuries of the central banks. The program then says that nothing is recorded.
* Cîteaux and Hong Kong are listed and not drawn, because the geographic library has no point for them.
* The library had two separate records called *Bank of England* before this work. The new profile belongs to one of them. The other was left as it was.
* Screen reader use was not tried.
