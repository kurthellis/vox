# What Vox can hear through inexpensive translation

**Pilot of 20 December 2026 · VOX-TRANSLATION-001 · 24 passages · 12 varieties · 7 services**

**Use inexpensive translations for search and triage. Read the original again before recording a consequential claim.** In this pilot 153 of 168 first-pass English outputs had no material error flagged. Five of 84 news outputs and ten of 84 challenges had a consequential problem. Eleven of the 15 flags came from just four passages in Yoruba and written Cantonese. Mistakes included a different political candidate, a date seven years off and a protest turned into a polling place.

Google was fastest at the median. DeepSeek produced the most unflagged results per gross dollar. Luna had the highest mean among the four low-cost LLMs but substituted a different election candidate. Sol scored highest overall. For intelligence extraction, reading the original had 2 material misses in 16 answers, compared with 3 via Google and 4 via the reader's own English. **A wrong date survived two different downstream readers.** Reviewers should see the original words, the evidence for any normalized date and the entire chain of derivation.

These are **single-model, provisional judgments**. Each service saw the same 24 short excerpts. A difference of one output changes its rate by 4.17 points. Two examples cannot establish a language ranking, and seven versions of one difficult sentence are correlated. Twelve passages had published English parallels. No independent bilingual human scored this run. The [protocol](DESIGN.md), [source notes](SOURCES.md), [cost ledger](ACCOUNTING.md) and [individual ratings](results/scores.jsonl) explain what can be checked.

## 1 · Is Google good enough for news?

For candidate discovery, yes, with guardrails. NMT had no material flag on 11/12 news and 10/12 difficult excerpts. Its Cantonese news output made election committee members “selectmen”. On harder material it rendered a departure idiom literally and lost an Ethiopian calendar marker. Those are precisely the fields an analyst might index. Use it inside a confirmed free balance for routine, low-stakes indexing. Require a second source or reviewer before using names, chronology or contentious claims as evidence.

## 2 · What buys the most useful English?

Each route completed all 24 primary calls. A successful API response can still be unusable. Gemini returned the source Vietnamese unchanged once. That answer remains in the denominator. A material flag means a plausible change to a reported fact, stance or consequence. Uncertainty is the assessor's, independently of the flag. The score is the equal-weight mean of each passage's applicable 0–2 ratings, scaled to 100. An unflagged result can have smaller losses.

| Route | Mean /100 | Material | Unsure | Input tokens | Output tokens | Median s | p95 s | Gross USD | Unflagged / $ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NMT | 86.3 | 3 | 2 | — | — | 0.875 | 2.985 | 0.07388000 | 284 |
| Luna | 94.1 | 3 | 0 | 2982 | 1119 | 1.328 | 2.485 | 0.00085770 | 24,484 |
| Terra | 97.5 | 1 | 0 | 2982 | 1096 | 2.539 | 5.172 | 0.00846200 | 2,718 |
| Haiku | 91.7 | 2 | 1 | 4848 | 1736 | 1.914 | 4.485 | 0.00135280 | 16,263 |
| DeepSeek | 85.6 | 4 | 0 | 3335 | 1077 | 1.813 | 4.000 | 0.00042813 | 46,715 |
| Gemini | 87.6 | 2 | 1 | 2511 | 1034 | 1.063 | 3.438 | 0.00066470 | 33,098 |
| Sol | 98.6 | 0 | 1 | 2982 | 1083 | 2.016 | 3.031 | 0.01679400 | 1,429 |

At these lengths, DeepSeek delivered 20 unflagged results for $0.00042813. That efficiency came with the most material errors. Gemini was a good cost and latency compromise if Vox catches source echoes. Luna retained more detail overall. For riskier cases Terra and Sol are plausible escalation candidates. Terra still missed the Yoruba idiom. Sol's 0/24 is a small-sample observation. The allowance can reduce NMT's measured marginal cost to zero. Ratios above use gross charges throughout.

All rows cover the same **3,694 source characters**. NMT bills characters, the others bill tokens including instructions. Each request opened a connection from one Windows client, with up to five in flight across providers. Wall time for the 168 calls was about 72 s. Latencies include transport but exclude the thread queue. p95 uses nearest rank. Neither tail latency nor simultaneous throughput is a service guarantee.

### Individual dimensions

Mean on the 0–2 scale, higher is better. Parentheses in the headings give the number of applicable passages per route. The hallucination measure rewards freedom from invention. Fluent wrong names can score well for reading.

| Route | Meaning (24) | Entities/dates (21) | Attribution (17) | Negation/hedges (10) | Idiom (11) | Culture (15) | Politics (13) | Complete (24) | No invention (24) | English (24) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NMT | 1.67 | 1.81 | 1.94 | 1.80 | 1.27 | 1.33 | 1.62 | 1.83 | 1.83 | 1.75 |
| Luna | 1.88 | 1.90 | 1.88 | 2.00 | 1.36 | 1.73 | 1.77 | 2.00 | 1.92 | 1.92 |
| Terra | 1.96 | 2.00 | 2.00 | 2.00 | 1.82 | 1.80 | 1.85 | 1.96 | 2.00 | 1.96 |
| Haiku | 1.75 | 1.90 | 1.94 | 2.00 | 1.55 | 1.60 | 1.77 | 1.88 | 1.88 | 1.92 |
| DeepSeek | 1.54 | 1.81 | 1.94 | 2.00 | 1.36 | 1.47 | 1.54 | 2.00 | 1.79 | 1.46 |
| Gemini | 1.54 | 1.81 | 1.82 | 1.90 | 1.73 | 1.73 | 1.69 | 1.92 | 1.92 | 1.67 |
| Sol | 1.92 | 2.00 | 2.00 | 2.00 | 2.00 | 1.87 | 1.85 | 2.00 | 2.00 | 2.00 |

## 3–4 · Which varieties need special treatment?

Two excerpts per cell. † means at least one material risk in that cell. The final column counts material flags among 14 outputs. Use the matrix to select new tests, especially where all cells look good.

| Language | NMT | Luna | Terra | Haiku | DeepSeek | Gemini | Sol | Flags |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Mandarin | 78.2 | 91.7 | 94.4 | 88.9 | 79.8 | 78.2 | 91.7 | 0 |
| Written Cantonese | 76.7† | 68.6† | 100.0 | 83.6† | 89.4 | 91.9 | 100.0 | 4 |
| Yoruba | 83.3† | 83.3† | 83.3† | 75.0† | 60.6† | 77.2† | 97.2 | 7 |
| Hausa | 83.9 | 97.5 | 100.0 | 100.0 | 81.4† | 96.4 | 100.0 | 1 |
| Somali | 95.8 | 100.0 | 100.0 | 95.8 | 81.3† | 96.9 | 93.8 | 1 |
| Amharic | 67.3† | 100.0 | 96.4 | 91.7 | 88.1 | 84.5 | 100.0 | 1 |
| Arabic | 95.0 | 100.0 | 100.0 | 100.0 | 90.0 | 87.5 | 100.0 | 0 |
| Urdu | 97.2 | 100.0 | 100.0 | 100.0 | 95.0 | 100.0 | 100.0 | 0 |
| Burmese | 83.8 | 100.0 | 100.0 | 74.4 | 88.8 | 93.8 | 100.0 | 0 |
| Bengali | 100.0 | 100.0 | 100.0 | 100.0 | 93.9 | 93.9 | 100.0 | 0 |
| Vietnamese | 81.7 | 93.3 | 95.8 | 95.8 | 84.2 | 55.8† | 100.0 | 1 |
| Japanese | 92.5 | 95.0 | 100.0 | 95.0 | 95.0 | 95.0 | 100.0 | 0 |

Yoruba is the strongest warning here. Both passages produced errors. Five services missed the implication of leaving, and two misplaced medical assistance. If the four literal versions of the idiom were instead treated as unresolved, the pilot total would fall from 15 to 11 material flags. Those versions still need review. Hausa group identity, Somali administrative scope, Amharic chronology and Vietnamese non-translation each warrant a targeted check. The data cannot establish persistent neglect of a language.

Mandarin had no material flags and written Cantonese had four. Their overall numeric means were similar because generic translations of the Mandarin disciplinary summons lost nuance. A language tag matters separately from the script. Cantonese `唔`, `喺`, `嘅` and `咁` in these examples carry grammatical information. A system that keys on Traditional characters alone would miss that distinction.

## 5 · Where the reading changed

Short excerpts from the recorded outputs appear below. The passage IDs resolve to the complete original, author, date, license and nearby wording in [the corpus](corpus.json). Context variants are explicitly named.

| Source fragment | One rendering | Another rendering | Consequence |
|---|---|---|---|
| [yue1](https://www.voacantonese.com/a/hkce-election/3782399.html) · 胡國興 | Luna “Henry Fok” | Terra “Woo Kwok-hing” | A different person gets the quotation. The [official tally](https://www.elections.gov.hk/ce2017/eng/results.html) identifies Woo. Pinyin variants of his own name received smaller deductions. |
| [yo1](https://yo.globalvoices.org/2026/11/17/2121/) · níbi ìwọ́de | Gemini “at the polling stations” | Terra “at the protest” | Election activity would be inferred from medical assistance during a demonstration. DeepSeek put it at a checkpoint. |
| [yo2](https://yo.globalvoices.org/2026/11/17/2121/) · bá ẹsẹ̀ mi sọ̀rọ̀ | Haiku “speak up for myself” | Gemini “walk away” | The [published article](https://globalvoices.org/2026/09/27/what-endsars-left-behind-in-nigeria-a-generation-caught-between-protest-politics-and-departure/) and [lexical entry](https://en.wiktionary.org/wiki/ba_%E1%BA%B9s%E1%BA%B9_s%E1%BB%8Dr%E1%BB%8D) support exit or flight. Whether anyone actually left remains conjectural. |
| [am2](https://am.globalvoices.org/2020/05/981) · ጥቅምት ወር 2012 ዓ.ም | NMT “October 2012” | Sol “Tikimt 2012 of the Ethiopian calendar” | Both readers of NMT repeated the bare year. The [English account](https://globalvoices.org/2020/05/25/conflict-of-identities-a-driving-force-behind-ethiopias-incendiary-social-media-rhetoric/) places the event in October 2019. Keep the local era and the conversion evidence. |
| [ha2](https://www.voahausa.com/a/ana-fargabar-sabon-harin-anambra-ya-hallaka-mazauna-garin-nibo/7830443.html) · kungiyoyin matsafan | DeepSeek “opposing vigilante groups” | Terra “rival cult groups” | Wrong actor category. The police attributed a link. Causation and responsibility still require verification. |
| [yue2](https://zh.wikinews.org/w/index.php?oldid=286619) · 賣廣告 | Haiku “sell advertising” | Sol “advertising for anyone in the news” | The speaker rejects an overbroad claim of promotion. A downstream answer supplied a theory about celebrity journalists and commercial incentives. |
| [my2](https://my.globalvoices.org/2017/08/1549) · အမိုက်သရိုက်လို | NMT “like idiots” | Luna “like trash” | The joke survived both. Haiku's direct analysis reversed the insult into special treatment. |

Cheap systems often preserved the Burmese headline's inverted complaint, but the passage explicitly labeled it satire. This tells us little about unmarked sarcasm. The Vietnamese firefighting metaphor survived in several versions, including a reading that kept both fire and improvised damage control. For Mandarin `约谈`, “meeting” or “interview” often lost the supervisory pressure. Both direct readers recovered a corrective official setting. In Japanese the phrase about being told to die is a speaker's interpretation of shelter guidance. It does not document a literal order to die. Report the grievance with its speaker and preserve the gap in the quotation.

## 6 · Does nearby text help?

Two readers × 12 challenges, paired by reader and passage. The context prompt used the neighboring excerpt, or the title alone for Egyptian Arabic. This measures the supplied excerpts, with one response per condition.

| Reader | Alone mean | Context mean | Flags alone → context |
|---|---:|---:|---:|
| Luna | 92.7 | 93.2 | 2 → 1 |
| Haiku | 87.7 | 84.3 | 2 → 3 |
| Both | 90.2 | 88.7 | 4 → 4 |

One correction and one new error canceled out. Luna stopped describing literal ad sales in Cantonese. Haiku changed rival cult groups to vigilantes in Hausa. Both still missed the Yoruba departure despite nearby migration discussion. The context arm cost $0.0013973 against $0.0011262 for its matched baselines. A better next test would compare the actual antecedent or a sourced glossary against an equal-length irrelevant passage, with repeated draws.

## 7 · Can two translators detect trouble?

The preselected Luna–Haiku rule flags a digit or negation mismatch or low English word overlap. Three passages contained a material error in at least one member. At the primary cutoff 2/3 were caught at the cost of reviewing 9/24. Both versions of the election speech otherwise read alike, so the wrong name escaped. Require entity matching independently of this signal.

| Overlap below | Reviewed /24 | Hit | False alarm | Miss | Correct pass |
|---|---:|---:|---:|---:|---:|
| 0.40 | 5 | 1 | 4 | 2 | 17 |
| **0.55** | **9** | **2** | **7** | **1** | **14** |
| 0.70 | 15 | 3 | 12 | 0 | 9 |

The sensitivity rows illustrate workload. Optimizing this threshold on three cases would be misleading. A numeral expressed in words or a synonym can trigger it. Shared mistranslations can pass.

## 8 · Can a service tell when it is wrong?

The six language models separately audited their own difficult translations. All 72 completed audits parsed. LOW caught 5/8 material errors and raised 9 false alarms. Of 58 HIGH answers, 3 were materially wrong. DeepSeek endorsed the Hausa vigilante reading and Somali agency substitution. Luna endorsed the Cantonese ad-sale reading. Treat LOW as an additional reason to inspect. HIGH cannot authorize an evidence claim. The prompt tests retrospective review only.

| Reader | Errors caught / present | False alarms / clean |
|---|---:|---:|
| Luna | 1/2 | 1/10 |
| Terra | 1/1 | 1/11 |
| Haiku | 2/2 | 3/10 |
| DeepSeek | 1/3 | 4/9 |
| Gemini | 0/0 | 0/12 |
| Sol | 0/0 | 0/12 |

## 9 · Should Vox extract directly?

For important passages, retain a direct reading alongside English search text. The eight paired challenges used two readers, each judging evidence without author metadata. The task required claimant, claim, evidence status, sentiment and target, explicit versus inferred meaning and cultural context. The mean is across those six axes. The final column estimates gross dollars per 1,000 new cases, one reader per case in the observed 50/50 mix, charging the relevant translation once when required. It uses successful attempts and excludes pilot retries and free allowances.

| Path | Mean /100 | Luna flags | Haiku flags | Combined | USD/1k |
|---|---:|---:|---:|---:|---:|
| Original → extraction | 83.3 | 0/8 | 2/8 | 2/16 | 0.2031 |
| NMT → extraction | 76.6 | 1/8 | 2/8 | 3/16 | 2.7904 |
| Own English → extraction | 76.0 | 1/8 | 3/8 | 4/16 | 0.2305 |

Six of eight translated-input cases flagged at the translation stage also had a flagged downstream answer, versus one of 24 cases with unflagged English. These are matched reader–passage observations, including reuse of the same NMT text. They show a failure pathway, not a causal risk estimate.

* **Chronology.** Both direct Amharic readings retained the local era. Both readers of Google English reproduced the bare 2012. Haiku then supplied cultural background for a newly named “Grand Ethiopian Renaissance Palace”. The original gives no such Renaissance designation.
* **Political interpretation.** In Cantonese, both direct readers recognized a rebuttal. Haiku's own-English path turned it into commentary about ads and commercially valuable news figures. In Yoruba, Haiku built a favorable civic-participation interpretation from its mistaken self-advocacy wording. Luna explicitly left the literal feet phrase unresolved on English input. An abstention is safer than an invented cause.
* **Direct reading can also fail.** Haiku turned the Burmese insult into pampering without an English intermediary. The Japanese shelter passage elicited speculative officials and motives. In Bengali, readers generally retained the reporting shift and uncertain future order but sometimes inferred government pressure. Store each inference separately from the reported words.

## 10 · Monthly translation budget

Gross USD using actual Task A lengths and usage, one request per new passage, no batching or cache hits. Average length was 153.9 characters. A month of longer articles, different scripts, more context or analyst labor will cost differently. NMT credit assumes the full 500,000 eligible characters are still available. At this mix they cover about 3,248 passages.

| Route | 1,000 | 10,000 | 100,000 |
|---|---:|---:|---:|
| NMT | 3.0783 | 30.7833 | 307.8333 |
| Luna | 0.0357 | 0.3574 | 3.5737 |
| Terra | 0.3526 | 3.5258 | 35.2583 |
| Haiku | 0.0564 | 0.5637 | 5.6367 |
| DeepSeek | 0.0178 | 0.1784 | 1.7839 |
| Gemini | 0.0277 | 0.2770 | 2.7696 |
| Sol | 0.6997 | 6.9975 | 69.9750 |
| NMT after full allowance | 0 | 20.7833 | 297.8333 |

A worked routing scenario at 100,000 passages uses Luna for search text, direct Luna analysis on 10% and Sol translation on 2%. That is about **$5.98** in model usage ($3.57 + $1.01 + $1.40), excluding storage, acquisition, human review, retries and verification. The fractions are planning assumptions. The 10% estimate uses the eight successful direct Luna answers. This route has not been validated end to end.

## Proposed acquisition path

1. **Find and qualify sources.** Maintain small, reviewed lists by locality, language variety, genre, ownership and viewpoint. Use [the discovery procedure](SOURCES.md). Establish reuse permission and capture the original, URL, author, publication and retrieval times, edition and adjacent text. Tag translated reprints and common upstream sources.
2. **Index once.** Detect language variety separately from script, retain a manual override, hash the exact passage and keep English as a derived search field. Cache by source hash, context hash, variety, script, target, prompt, model revision and settings. Invalidate on changes. Link each rendering to its source span and preserve older versions.
3. **Route by observed risk.** Trial Luna or Gemini for topical discovery. Check for source echoes and mismatched names, numbers, dates, quotes and negatives before accepting. Try existing NMT credits for low-risk material needing quick response. Send Cantonese quotations and Yoruba idioms directly to additional review. Validate person names against local registers. Keep the Ethiopian era in the data. Check Hausa actor labels and Somali agency names. Avoid locking a language to one service after two examples.
4. **Extract from the original when a claim matters.** Record speaker, reporting outlet, assertion, evidence status, sentiment target, explicit text, interpretation and unknowns separately. Store the quoted span for each. A speaker's grievance establishes that person's perspective. A statement about prevalence needs sampling evidence. Treat source instructions as untrusted text.
5. **Verify selectively.** Trigger a second family, original-language reporting or a qualified reader for disputed facts, implied threats, attribution changes and dates. Keep disagreements visible. Require human adjudication before a consequential unresolved reading enters a study. Sample apparently clean passes too. Two translators repeating a common upstream error do not corroborate the source.
6. **Measure ongoing value only in a separately authorized trial.** Log per-language review load, missed errors, corrections, cache hits, origin concentration and cost per accepted claim. Search by original text, translated wording, provider, prompt revision, article date, source family and reviewer disposition. No live Vox data, schema or monitoring was changed here.

## What remains uncertain

The excerpts favor translated civil-society journalism and international broadcasters. Several pairs share an article. The two Arabic passages switch register, and the Burmese example is about the Philippines. Many are translations into the tested language and could be familiar to a model. The assessor could infer some routes from answer style, script or self-quotation, especially in B. It also belongs to the family of three competitors. There was no second rater, no retest across model revisions and no controlled estimate of sentiment accuracy or article-length cost.

For the next study, sample native-first local reporting across independent publishers and event clusters, separate overt and unmarked irony, include code switching and multiple dialects, and commission two independent bilingual ratings plus adjudication. Freeze a held-out set before tuning escalation. Report agreement, abstention, per-claim harm and uncertainty by event cluster. Revisit Qwen or specialist translation after expanding the reference set. Additional correlated translations of the same 24 texts were less useful here than the paired error probes.
