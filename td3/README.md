# TD 3 — Quantifying and deciding

Session of 11 December 2026, final pack `2026-12-11-students-8`. Report: [`../reports/td3.md`](../reports/td3.md).

No model was called in TD 3. Every figure is a **replay**: our TD 1 traces ([`../td1/results/traces-td1.csv`](../td1/results/traces-td1.csv), 106 HTTP attempts), the TD 2 votes and routing rule `pairC-v2.2`, and the data of the day distributed by the instructor (prices and day-model traces, themselves a replay dated 25/09/2026).

## Rebuild from a fresh clone

From the root of the repository (Python 3, standard library only):

```
python3 td3/scripts/build_td3_replay.py        # table of the day + modified case (120B withdrawn)
python3 td3/scripts/configuration_outcomes.py  # historical outcomes per configuration, check mode
python3 td3/scripts/check_td3.py               # historical table (kit prices), check mode
python3 td3/scripts/build_cost.py td1/results/traces-td1.csv td3/results/cost-per-call.csv  # cost per call (Marc)
```

`scripts/build_td3_replay.py` rewrites `results/configuration-comparison-jour.csv`, `results/configuration-by-question-jour.csv`, `results/modified-case-comparison.csv` and `results/modified-case-by-question.csv`; on an unchanged clone, `git status` stays clean after it runs.

## One call computed by hand (prices of the day)

Trace line `groq:openai/gpt-oss-120b:C01` of [`traces-td1.csv`](../td1/results/traces-td1.csv) (2026-10-21 12:46:20, HTTP 200, verdict correct):

- Question C01: *revenue excluding VAT, in euro cents, of the orders placed from 2026-03-01 00:00:00 to 2026-06-01 00:00:00* (value 792 800 = reference).
- Model: `openai/gpt-oss-120b`, route Groq Developer.
- Tokens: 638 input, 102 output (`tokens_reasoning` = 20 is already inside the output count, so it is not added).
- Prices of the day ([`data/day-prices.csv`](data/day-prices.csv), price date 2026-12-02, source https://console.groq.com/docs/models): 0.33 USD per million input tokens, 0.71 USD per million output tokens.
- API equivalent = (638 × 0.33 + 102 × 0.71) / 1 000 000 = (210.54 + 72.42) / 1 000 000 = **0.00028296 USD excl. tax**.
- Same value in [`results/cost-per-call.csv`](results/cost-per-call.csv), line 2 (0.0002830, rounded).
- Real spend: N/A (no dated proof of the Groq plan used in the repository); never added to the API equivalent.

## Where each file is

| Required by the assignment | File(s) |
|---|---|
| Data of the day, as received | [`data/day-prices.csv`](data/day-prices.csv), [`data/traces-day-model.csv`](data/traces-day-model.csv) (official copy; [`data/traces-day-model-compact.csv`](data/traces-day-model-compact.csv) is the projection used by the script) |
| Configuration table and the file that computes it (Step 1) | [`results/configuration-comparison-jour.csv`](results/configuration-comparison-jour.csv), per question [`results/configuration-by-question-jour.csv`](results/configuration-by-question-jour.csv), built by [`scripts/build_td3_replay.py`](scripts/build_td3_replay.py) |
| Supporting tables | tokens [`results/token-audit.csv`](results/token-audit.csv) (Maya); cost per call [`results/cost-per-call.csv`](results/cost-per-call.csv), [`analysis/cost-method.md`](analysis/cost-method.md), [`scripts/build_cost.py`](scripts/build_cost.py) (Marc); outcomes [`results/configuration-outcomes.csv`](results/configuration-outcomes.csv), [`analysis/configuration-outcomes.md`](analysis/configuration-outcomes.md) (Mohamed); historical table [`results/configuration-comparison.csv`](results/configuration-comparison.csv), [`scripts/check_td3.py`](scripts/check_td3.py), [`archive/yasmine-integration.md`](archive/yasmine-integration.md) (Yasmine) |
| Decision (Step 2) | [`analysis/decision.md`](analysis/decision.md) (prices of the day and modified case; validated by Mohamed Diawara); first version at the kit prices by Raphaël: [`archive/decision-historique-prix-kit.md`](archive/decision-historique-prix-kit.md) |
| Tipping point, uncertainty, limits (Step 3) | [`analysis/analysis.md`](analysis/analysis.md) |
| Three slides | [`slides/slides.pptx`](slides/slides.pptx), [`slides/slides.pdf`](slides/slides.pdf); French oral support in 6 slides: [`slides/slides-fr-6slides.pptx`](slides/slides-fr-6slides.pptx), script [`slides/script-oral-fr.md`](slides/script-oral-fr.md) |
| Modified case of the day (Step 5) | instructions [`data/modified-case-en.md`](data/modified-case-en.md); analysis [`analysis/modified-case.md`](analysis/modified-case.md); tables [`results/modified-case-comparison.csv`](results/modified-case-comparison.csv), [`results/modified-case-by-question.csv`](results/modified-case-by-question.csv) |
| Each figure of slide 3 linked to its evidence (Step 6) | [`slides/slide3-sources.md`](slides/slide3-sources.md) |
| Sources and limits of the data | [`README_SOURCES.md`](README_SOURCES.md) |
| Cross-review | [`reviews/review-A.md`](reviews/review-A.md), [`reviews/review-B.md`](reviews/review-B.md), [`reviews/review-C.md`](reviews/review-C.md): technical recalculations prepared; **human reviewer validation pending** |
| Demonstration video (one call, the verdict, the vote) | **to be added** |
