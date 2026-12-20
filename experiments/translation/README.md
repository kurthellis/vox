# Vox translation pilot

A stand-alone standard-library experiment. [Findings and recommendations](FINDINGS.md) · [Protocol](DESIGN.md) · [Source notes and discovery](SOURCES.md) · [Accounting](ACCOUNTING.md) · [Numeric results](results/summary.json).

Run from the repository root with Python 3.12. This directory has no dependence on the Vox database, launcher, ingestion loop or scheduler. No paid call occurs on import, during tests or during report generation.

## Reusing the comparison

The original run's private `.local/trial/comparison.html` is a single offline file. Open it directly. Use the selectors to compare two letters or read the whole set. Each passage has a new permutation. The challenge set mixes primary and context variants. Task B uses a separate set of labels. Enter any subset of judgments and notes before revealing identities. Export JSON to keep a backup. Storage for local files depends on the browser and file location. Import checks the deck IDs and asks before overwriting matching entries. The file contains the reveal key and should stay with the reviewer.

The public [scored attempts](results/scores.jsonl) omit raw responses, prompts, API receipt IDs and evaluator worksheets. Each line carries outcome, route, version, usage, time, cost and, when graded, the blind label, applicable scores, risk flag and rationale. The [summary](results/summary.json) contains model, language, phase and difficulty rollups, deck and rating fingerprints, volumetric costs and error-detection counts. Anyone can inspect those results without a provider account. The archived input is [corpus.json](corpus.json).

## Offline checks and dry run

```powershell
python experiments/translation/test_trial.py -v
New-Item -ItemType Directory -Path .local/repeat -Force
Copy-Item experiments/translation/corpus.json .local/repeat/corpus.json
python experiments/translation/bench.py A --folder .local/repeat
```

Use a fresh folder for a **new** study. Never replace a previous corpus in place. The check above prints planned calls and worst-case reservations. Optional inventory uses provider catalogs only. It prints selected model IDs, language codes, prices and HTTP status. Inspect current rate cards and update the constants and version before a new paid run. Only use public, permitted content. The script looks for `GOOGLE_CLOUD_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` and `OPENROUTER_API_KEY` in the Windows user environment, then the process environment. Keep credentials out of the project and command line.

```powershell
python experiments/translation/providers.py
```

## Replication plan

The following commands default to **planning only**. To authorize spending, append `--run` to the intended phase after reviewing the prices, remaining budget and estimated reservations. The first pass creates the corpus fingerprint. Finish the primary round before planning downstream phases. Use `--only` for subsets. The eight IDs are the original Task B selection.

```powershell
python experiments/translation/bench.py smoke --folder .local/repeat --limit 1.65
python experiments/translation/bench.py A --folder .local/repeat --limit 1.65
python experiments/translation/bench.py context --routes luna haiku --folder .local/repeat --limit 1.65
python experiments/translation/bench.py B --routes luna haiku --only zh2 yue2 yo2 ha2 am2 my2 bn2 ja2 --folder .local/repeat --limit 1.65
python experiments/translation/bench.py audit --folder .local/repeat --limit 1.65
python experiments/translation/bench.py status --folder .local/repeat
```

The cumulative limit applies to **one journal**, including smoke tests, partial responses, unknown charges and retries. It cannot account for other folders or other clients. Each SQLite transaction reserves a conservative input envelope and maximum output at configured rates before dispatch. OpenRouter also has input and output price caps. A completed response replaces the hold with a usage-based charge. Unpriced attempts and interrupted work retain their reservation. Billing changes outside the configured rates require a new estimate. The application ceiling is $1.80 gross. No allowance is deducted to free up spending capacity.

Successful jobs are skipped. Repeating a failed job with the same request and attempt number is a no-op. Review unresolved holds before using `--attempt 2` with the original phase options. For B this increases the output cap from 340 to 1,200. For audits it goes from 112 to 512, plus 384 on Sol in both cases. The prompt stays the same. Never blindly resubmit jobs on timeout. Failures preserve status and any parsed partial output. HTTP error bodies, headers and hidden reasoning are excluded.

## Blinding and scoring

After all intended calls have settled, generate both decks. Give the assessor only `blind-A.json`, `blind-B.json` and the empty worksheets. Copy the worksheets to `marks-A.json` and `marks-B.json` in the same folder and fill every label before locking. Keep `key-*.json` and the private journal away from the assessment.

```powershell
python experiments/translation/review.py A --folder .local/repeat
python experiments/translation/review.py B --folder .local/repeat
```

Use `.` for an inspected, fully sound answer. A lowercase dimension reduces its score from 2 to 1 and uppercase sets it to 0. Add `!` for material risk and `?` for judge uncertainty. A note after a colon is required for material or major errors. For instance, `!mN:Wrong year`. Task A keys in order are `m n a u i c p o h r`. Task B keys are `w m s t e c` for claimant, claim, status, sentiment and target, explicit versus inferred and cultural context. See [review.py](review.py) for applicability. Missing axes are inapplicable. No zero imputation. Severe and material are distinct.

```powershell
python experiments/translation/review.py A --folder .local/repeat --marks .local/repeat/marks-A.json
python experiments/translation/review.py B --folder .local/repeat --marks .local/repeat/marks-B.json
python experiments/translation/report.py --folder .local/repeat
```

Decks and score files are create-only. The report reconstructs both shuffles from the journal and rejects mismatches. This is an audit check, not tamper resistance. The full comparison workflow requires at least one completed result in each task. The generated JSONL files and HTML stay in the ignored study folder. Use a separate reviewer copy of the blind decks to collect independent ratings. Never overwrite an existing lock.

## Data dictionary

* `id` is the corpus key. `label` combines the passage and randomized letter within A or B. `task` distinguishes primary A, context, the three B pipelines, self-review and smoke.
* `tin` and `tout` are provider tokens. `chars` counts billable Google source code points only. `usd` uses the listed price basis or, if `held` is true, a reservation. A partial consumes budget but gets no quality score.
* `mean` is the mean of per-answer percentages. `axes` contains the mean on the 0–2 scale and applicable count. `bad` counts material flags. `unsure` counts judge uncertainty. The two tasks are scored separately.
* A positive detection means escalation. `tp` and `fp` are caught material errors and false alarms. `fn` and `tn` are missed errors and correct passes. For the pair, either member can make a passage positive. `monthly` stores gross then allowance scenario in dollars.
* Private `records.jsonl` holds request payloads, version, prompted text, model returns, usage and timing, keyed by a content digest. `trial.sqlite` is authoritative for restart and holds. Do not publish either file.
