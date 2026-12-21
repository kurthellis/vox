# Listening Posts · 1.7.0

## Read a field briefing

Open Listening Posts and select a local investigation. Inspect top ten sets a cap and sorts by score. Change the order to compare time and thread coverage. Select Original terms & translations, switch between source and English labels and click a term to inspect its passage. Use the Cultural Lexicon for reading notes. A paired text collection illustrates vocabulary. Its counts describe the selected texts only. References consulted manually do not contribute to cloud frequencies.

## Reuse the format

Import two permitted [snapshots](PULSE.md) with distinct IDs. On the language snapshot add `"parent":"commute"`. On the evidence snapshot with ID commute add a brief like this one, replacing the examples and extending sections as needed.

```json
{
  "brief": {
    "date": "20 Dec 2026",
    "words": "commute-words",
    "audit": "Record the cutoff, draw sizes, exclusions and thread reach.",
    "sections": [
      {"heading":"What changed","text":"Date the action and distinguish proposals from decisions.","links":[["Record","https://example.org/record"]]},
      {"heading":"Official and domestic accounts","text":"Separate the authority’s claim from domestic reporting.","links":[]},
      {"heading":"Local readings","text":"Contrast independent analysis with observed replies and gloss key expressions.","links":[]},
      {"heading":"Disagreement","text":"Explain competing readings, a counterexample and a missing perspective.","links":[]},
      {"heading":"What remains unknown","text":"State what evidence would distinguish the accounts and the next question.","links":[]}
    ]
  }
}
```

Give each factual section direct references. Verify both IDs after import. Missing partner IDs are possible because either half can arrive first. Freeze corrections under fresh IDs. Only import material you have permission to keep. Do not package private studies with releases.

## Source checks and collection

The [register](../vox/communities.json) records 38 routes. On 20 December 2026, 12 were ready for the specified use, five manual, 14 permission dependent and seven unavailable here. All 26 earlier discovery leads received a follow-up. A reachable landing page establishes neither full-text reliability nor permission. An unavailable result describes this check only. Zero local records can coexist with manual references.

**Collect one question** requests one page of at most 50 comments on a single question from Academia, Expatriates, Money, Travel or Workplace. Review the [terms](https://stackoverflow.com/legal/api-terms-of-use) and [endpoint](https://api.stackexchange.com/docs/comments-on-posts) first. Enter a numeric question ID and up to 92 UTC days, excluding the last date. Oldest entries come first. No answer comments, pagination, retries, scheduler or model call. Inspect licenses and credits before reuse. Scores can change, and deleted contributions are invisible. Sorting this page cannot recover omitted posts. Observe provider backoff. Keep only appropriate research material.

Additional checks below concern discovery only. Manual reading carried no metered charge. Licensing costs for further use are unknown.

* Brazil, Poland, Saudi Arabia and Indian city forums on Reddit yielded public pointers. Local moderators, voting, language choice and search visibility can overrepresent frustration or professional advice. Use references only pending [access clearance](https://developers.reddit.com/docs/guides/faq). No defensible full time, score or cross-thread frame here. City tags cannot establish language or residence. Regional Indian-language coverage remains thin.
* A Russian Habr Career result advertised work. Employer selection and listing visibility preclude using it as community reaction. No validated comment sampling route. Polish evidence cannot substitute for Russian discussion.
* YorubaNames supports lexical checking of names. A Nairaland language thread cannot establish speaker identity. A Hausa news route was blocked here. No usable chronological, ranked or balanced Yoruba or Hausa discussion sample. English and Pidgin evidence stays separate.
* Published Japanese customer requests are selected by an operator. Hong Kong press quotations are editorial selections. Neither allows reconstruction of board moderation or a ranked draw. Distinguish written Cantonese from Mandarin even in traditional script.

## Sampling results

The private pilot used a separate, larger historical selection. Of 522 returned comments, 284 were retained on 16 selected questions. The topic screen precedes all draws. Compare the first ten entries under each rule.

|Frame|Comments|Time, distinct threads|Score, distinct threads|Across threads, distinct threads|
|---|---:|---:|---:|---:|
|Hiring|181|1|3|7|
|Housing|18|3|3|3|
|Mobility|85|1|4|6|

For hiring, both time and score returned ten Workplace contributions. Thread rotation brought in five from Academia. Mobility changed from ten Workplace contributions to six by score and five by rotation. Housing retained the same three threads and the same 7/3 site split in all draws. Neither unchanged composition nor changed visibility establishes agreement. Search hits, quotations of the same story and reposts can share an origin. Check before treating them as corroboration. No coordination inference follows from similarity.

## Translation routing

Reused the [frozen experiment](https://github.com/kurthellis/vox/tree/ddf47fde0b9b76c3b58328872c2bb6b0423314ac) without new paid calls. The existing review flagged 15 of 168 outputs, including 3 of 24 Google Cloud and 4 of 24 DeepSeek outputs. Five of seven systems missed a single Yoruba departure idiom. Cantonese failures included a substituted name, an electoral office and confusion over the target of a media criticism. Mandarin examples cannot validate Cantonese handling. These small correlated examples provide no general accuracy rate. No new independent bilingual adjudication.

1. Preserve source, locale, adjacent sentences and provenance. Check the local glossary and approved cached rendering by exact passage, language, version and context. Prefer dictionary readings for isolated terms.
2. With future budget approval only, use Luna by default and Sol for difficult Yoruba, written Cantonese and consequential ambiguity. Check each name, date, predicate, negative, uncertainty marker and object of criticism against the original. Verify institutional titles with an independent record.
3. For irony, dialect, slang, ambiguous agency or high impact, retain competing readings. Route to a competent bilingual reader or an approved higher-capability model with a request for alternatives. Never settle by majority vote. No standalone sarcasm or slang accuracy estimate is supported.
