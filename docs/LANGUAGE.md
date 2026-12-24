# Language and Culture

This instrument shows how people describe work, money and home in their own words, and sets those words beside what official statistics measure. The same records appear as a panel in any Study, as a full workspace, and as an opening from a person, a country, a tag or an original passage.

## Viewing guide

1. **Open the workspace.** Choose **Language** in the sidebar.
2. **Read.** Essays, regional briefings and short findings. Every finding names what speaks against it. Blue phrases open the figure, the person, the expression or the text behind them.
3. **Choose a place.** The row of countries under the tabs narrows everything. A city shows its country's records and says so.
4. **Lexicon.** Each expression has its reading, a literal and a natural translation, an explanation with its author, what is uncertain, sources, passages where it is used and related words in other languages. **Save to my lexicon** puts it in your Cultural Lexicon.
5. **Compare voices.** Choose up to six samples by collection, period, order and size. **Themes** compares shared subjects across languages. **Distinctive words**, **Most used words** and **Word cloud** show the vocabulary, with or without English. Select a word or a share to read the passages.
6. **Numbers.** Official statistics and counts from the texts, kept in separate lists. Each has a definition, limits, source and table.
7. **Text collections.** What each sample contains, how it was drawn and what is missing.

In a Study, add **Language and culture** and choose what it shows: a place overview, an essay, expressions, a comparison, a word cloud, figures, findings or the collections. With **Follow selections in this Study** on, it changes with the country selected on a map or in another panel. **Add to** in the workspace places what you are reading in the open Study.

## Four kinds of statement

| Kind | Where it appears | What it means |
|---|---|---|
| Said | Quotations and passages | Somebody wrote or said this. It may be wrong |
| Measured | Figures marked with a statistical source | A published statistic, with its definition and date |
| Counted | Figures marked with a number of texts | A count over a stated set of texts. It describes those texts |
| Interpreted | Essays, briefings, findings and explanations | A named author's reading of the three above |

## How counting works

* **Share of texts.** The number of texts containing a word or theme, divided by the texts in the sample. Both numbers are shown.
* **Interval.** A 95% Wilson interval for chance variation. It says nothing about who chose to write.
* **Themes.** A theme is a list of terms per language, shown under *Samples, sizes and word lists*. A list in one language is never exactly equal to a list in another, so treat small differences between languages as noise.
* **Distinctive words.** Words in a larger share of this sample's texts than of the others in the same language, kept when the log-odds difference is above 1.96 standard errors. Words from different languages are not contrasted with each other.
* **Word separation.** Chinese and Japanese are split with the Windows dictionary (ICU). Korean particles are removed only when the bare word also stands alone in the texts. Portuguese, Spanish and French use their own function-word lists. A French article or pronoun joined by an apostrophe is separated from its word, so *l’État* counts as *État*; the original text is unchanged. Web addresses are not counted.
* **Diversity.** The average share of different words in running windows of 100 words, so samples of different size can be compared.
* **Concentration.** The share of texts from the largest thread, the effective number of threads, and how many runs of nine content words appear in more than one text. Repetition by one writer is not agreement between writers; a collection's notes state known near-copies.
* **Order.** *First in time*, *most supported*, *across threads* and *evenly spread* can give different answers for the same collection. The order in use is always shown.

## Limits

A petition site, a poll and a parliament attract particular people. No sample here stands for a country. Language does not show where a writer lives, what they believe or who they are, so Vox records none of that. Writers without a public role get no profile and no name. Place filters use what a source covers.

## Records and tools

Schema 10 adds eight tables and rewrites none. Collections remain immutable Public Pulse snapshots.

| Read | Returns |
|---|---|
| `lang` | Everything for a `vox.query/1` selection: region, country, entity, tag, language, theme or text |
| `lang-lexeme`, `lang-measure`, `lang-essay`, `lang-piece` | One record with sources and links |
| `lang-compare` | `columns`: a JSON list of up to six samples `{case, group, period, lang, order, limit}` |
| `lang-passages` | The texts behind a `term` or `concept` in one sample |
| `lang-cases` | Collections, sizes, sampling and places |

`lang-import` accepts a `vox.culture/1` package with `evidence`, `concepts`, `measures`, `lexemes`, `essays`, `glosses` and `cases`. Without `"apply": true` it only reports problems. It refuses the whole package when:

* a quotation is not found, letter for letter, in the stored text it cites;
* a source, figure, person or expression is cited but not supplied;
* a finding does not say what speaks against it, or an essay lists no uncertainty;
* a count exceeds its denominator, or a figure has no source.

Importing again updates records of the same origin. `lang-save` adds an expression to the personal lexicon.

An essay is plain text with a few marks: `[[lex:id]]`, `[[m:id]]`, `[[bio:id]]`, `[[case:id]]`, `[[essay:id]]` and `[[study:id]]` link, and stand as a figure or entry when alone in a paragraph; `[^source]` cites; `> {ja case:text} original | English || note` quotes a stored text.

No model runs when a page is drawn. Comparisons are calculated once and kept until the texts or the word lists change.
