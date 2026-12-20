# VOX-TRANSLATION-001 · Study record

**20 December 2026 · research branch only.** Verified base [324dd345](https://github.com/kurthellis/vox/commit/324dd34588842f0f1bebf37d2ed6baa31d2461fb). Branch `experiment/vox-translation-001`. No production integration, database change, background activity, new subscription or human acceptance is implied. The commit containing this file identifies the published instrument and results. The final delivery receipt records the independently verified remote object and time.

## Consumption and failures

**$0.132566925 gross**, comprising $0.073960000 of Google character charges at list, $0.056909900 of direct model token charges at list and $0.001697025 of OpenRouter-reported inference costs. If the project had all eligible Google credit unused, the total would be **$0.058606925**. Remaining credit and net invoice charges are unknown. The $2 ceiling was enforced conservatively against gross estimated consumption, never against the discounted scenario. No paid retries beyond the journal.

| Phase | Attempts | Complete | Input | Output | USD incl. incomplete |
|---|---:|---:|---:|---:|---:|
| A | 168 | 168 | 19640 | 7145 | 0.102439330 |
| B-direct | 24 | 16 | 5051 | 8588 | 0.004799100 |
| B-nmt | 24 | 16 | 3565 | 7730 | 0.004221500 |
| B-own | 24 | 16 | 3694 | 8211 | 0.004474900 |
| audit | 82 | 72 | 16440 | 5032 | 0.014860975 |
| context | 24 | 24 | 6853 | 1424 | 0.001397300 |
| smoke | 7 | 7 | 310 | 40 | 0.000373820 |
| **Total** | **353** | **319** | **55,553** | **38,170** | **0.132566925** |

93,723 reported language-model tokens and 3,698 Google code points including the four-character probe. No cache or reasoning tokens were reported as consumed. Provider tokenizers differ. All 353 requested model IDs matched returned IDs. No transport failures or outstanding reservations were observed. The seven identical smoke inputs were a short Japanese weather sentence and excluded from primary ratings.

Haiku stopped at the generation cap on all 24 initial B calls and 10 audits. These 34 partials cost $0.0053789, already included. The first audit command's progress printer also encountered a shared-connection read race. The journal contained 314 attempts and passed SQLite integrity verification at that point. Reads now use the reservation lock. The next pass completed the 34 short responses with higher limits and five audits that had not yet started. The partial texts remain in the private journal. Only completed responses enter the blind decks. B responses often exceeded the requested six short lines, so their length and formatting could suggest model identity.

The full 353-row journal reconciled to the sum of charged holds, with no pending records. The [public rows](results/scores.jsonl) are filtered metadata and assessments. The [summary](results/summary.json) includes the two deck and score digests. Randomized order and private mappings were created before reading answers. Scoring locks preceded provider joins. This is an internal record of sequence, without external preregistration or an independent rater.

## Endpoints and price basis

Prices checked 20 December 2026, USD per million input / output tokens for ordinary short text unless indicated. The four inventory endpoints returned HTTP 200, followed by one successful smoke call per route. All seven returned an answer for both passages in every variety. That tests reachability and output, not certified competence. Labels and rates can change. Recheck before reuse.

| Service and documentation | Exact requested and returned ID | Basis and settings |
|---|---|---|
| [Google Cloud Translation Basic](https://cloud.google.com/products/translate/pricing) | `nmt` | v2, plain text, explicit source, English target. $20 per million characters. First 500,000 eligible characters per month as credit if unused. |
| [Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) | `gpt-6-luna` | $0.10 / $0.50, Responses, reasoning none |
| [Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | `gpt-6.1-terra` | $1 / $5, Responses, reasoning none |
| [Haiku 5.5](https://platform.claude.com/docs/en/models/haiku-5-5/overview) | `claude-haiku-5-5` | $0.10 / $0.50, Messages, thinking disabled |
| [DeepSeek Flash](https://openrouter.ai/deepseek/deepseek-v4-flash) | `deepseek/deepseek-v4-flash` | OpenRouter catalog $0.09 / $0.18. Cap $0.15 / $0.40. Cohere 13, DeepInfra 8 and StreamLake 3 primary calls. |
| [Gemini Flash Lite](https://openrouter.ai/compare/google/gemini-3.1-flash-lite/google/gemini-2.5-flash-lite) | `google/gemini-2.5-flash-lite` | OpenRouter catalog $0.10 / $0.40. Cap $0.12 / $0.50. Google AI Studio 24 primary calls. |
| [Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) | `gpt-6.2-sol` | $2 / $10, Responses, reasoning low |

Router costs use response-level `usage.cost` because upstream prices vary. Both router configurations disabled reasoning. Google [language support](https://docs.cloud.google.com/translate/docs/languages) and the live Basic language list covered `zh-CN yue yo ha so am ar ur my bn vi ja`. Arabic has a shared code for MSA and Masri here. The [OpenAI multilingual guidance](https://help.openai.com/en/articles/6742369-how-can-i-use-the-openai-api-with-text-in-different-languages) and [Claude guidance](https://platform.claude.com/docs/en/build-with-claude/multilingual-support) describe general multilingual use. No equivalent guaranteed 12-variety coverage matrix was established for these exact six LLM routes. The empirical record is primary. No model substitution or fallback was used. No extra service was purchased.

## Contribution and verification

The owner specified the mission, cases of interest, eligible credentials, budget and limits. The assigned name in the brief was Astra 6.3. The executing environment identified Codex based on GPT-6. Exact runtime build and effort setting were unavailable. No subagents or paid human reviewers. Codex selected and checked sources, prepared anchors and protocol, implemented the harness, ran the APIs, rated the masked outputs and drafted the analysis. The seven service roles are separately itemized above. Their tokens and charges do not include the coding session.

* Work began at approximately 15:41:21 UTC. First measured API call 15:49:29 UTC. Primary batch 15:55:20–15:56:32 UTC. Final measured call completed 16:01:41 UTC. The A and B scoring locks were written at 16:02:01 and 16:03:38 UTC. Accounting through 16:21 UTC covers approximately 40 minutes including research, implementation, calls, error recovery and review. Final publication time and full duration accompany delivery.
* Coding-session subscription tokens, effort, cache breakdown, equivalent list spend, net billing, pre-run wall estimate, summed CPU time and separate compute elapsed were unavailable. No rented cloud workers or scheduled jobs were launched. Local Windows execution used Python 3.12.10 and a headless Chrome test via existing Node and Playwright. Paid provider time is reflected in the attempt rows. No author-time charge was estimated.
* Checks cover budget contention, duplicate guarding, timeout holds, paid truncation, prompts and varieties, shuffling and scoring, usage and detection logic, and recomputation of public aggregates and rating hashes. Browser checks exercised initial masking, revealing and re-hiding, pair selection, notes and individual axes, reload, export and import, source rendering and all 32 passage views at 390 pixels. Raw captures and restricted artifacts remain in the ignored local folder.
* Positive evidence includes complete matched primary coverage, cost reconciliation, recovery of all partial attempts and a documented cascade from a calendar error to two extracts. Limitations include source concentration, single-model ratings, format clues, no independent bilingual panel and the progress read failure. No recurring acquisition or production release occurred. Human judgment and acceptance remain open.

## Tools created or reused

Reviewed the [handbook instrument registry](https://github.com/kurthellis/emergent-society-lab/blob/013539b3be896ad17945fa3cd93bd5ea66347805/docs/discovery/instruments/REGISTRY.json). No matching translation instrument was identified. Reused the repository's ignored local directory, public reference pages, model inventory endpoints and local test tooling. No shared governance files changed.

* [bench.py](bench.py) and [providers.py](providers.py) turn the corpus into versioned, budgeted calls with a resumable SQLite ledger. Input prices, route IDs and request schemas require revalidation before reuse.
* [review.py](review.py) generates separate blinded decks and applies explicit, passage-dependent ordinal rubrics. New corpora require new semantic checks and masks.
* [summarize.py](summarize.py), [report.py](report.py) and [compare.html](compare.html) reconstruct the study and produce portable private comparisons and shareable metrics. These are pilot tools. Quantitative checks do not validate the linguistic ratings. See [the runbook](README.md) for exact inputs and commands.
