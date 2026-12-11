# TD 3 — Quantifying and deciding

Session of 11 December 2026, final pack `2026-12-11-students-8`. Report: [`reports/td3.md`](reports/td3.md).

No model was called in TD 3. Every figure is a **replay**: our TD 1 traces ([`../TD1/results/traces-td1.csv`](../TD1/results/traces-td1.csv), 106 HTTP attempts), the TD 2 votes and routing rule `pairC-v2.2`, and the data of the day distributed by the instructor (prices and day-model traces, themselves a replay dated 25/09/2026).

## Rebuild from a fresh clone

From the root of the repository (Python 3, standard library only):

```
python3 TD3/build_td3_replay.py        # table of the day + modified case (120B withdrawn)
python3 TD3/configuration_outcomes.py  # historical outcomes per configuration, check mode
python3 TD3/check_td3.py               # historical table (kit prices), check mode
python3 TD3/build_cost.py TD1/results/traces-td1.csv TD3/cost-per-call.csv  # cost per call (Marc)
```

`build_td3_replay.py` rewrites `configuration-comparison-jour.csv`, `configuration-by-question-jour.csv`, `modified-case-comparison.csv` and `modified-case-by-question.csv`; on an unchanged clone, `git status` stays clean after it runs.

## One call computed by hand (prices of the day)

Trace line `groq:openai/gpt-oss-120b:C01` of [`traces-td1.csv`](../TD1/results/traces-td1.csv) (2026-10-21 12:46:20, HTTP 200, verdict correct):

- Question C01: *revenue excluding VAT, in euro cents, of the orders placed from 2026-03-01 00:00:00 to 2026-06-01 00:00:00* (value 792 800 = reference).
- Model: `openai/gpt-oss-120b`, route Groq Developer.
- Tokens: 638 input, 102 output (`tokens_reasoning` = 20 is already inside the output count, so it is not added).
- Prices of the day ([`day-prices.csv`](day-prices.csv), price date 2026-12-02, source https://console.groq.com/docs/models): 0.33 USD per million input tokens, 0.71 USD per million output tokens.
- API equivalent = (638 × 0.33 + 102 × 0.71) / 1 000 000 = (210.54 + 72.42) / 1 000 000 = **0.00028296 USD excl. tax**.
- Same value in [`cost-per-call.csv`](cost-per-call.csv), line 2 (0.0002830, rounded).
- Real spend: N/A (no dated proof of the Groq plan used in the repository); never added to the API equivalent.

## Where each file is

| Required by the assignment | File(s) |
|---|---|
| Data of the day, as received | [`day-prices.csv`](day-prices.csv), [`traces-day-model.csv`](traces-day-model.csv) (official copy; [`traces-day-model-compact.csv`](traces-day-model-compact.csv) is the projection used by the script) |
| Configuration table and the file that computes it (Step 1) | [`configuration-comparison-jour.csv`](configuration-comparison-jour.csv), per question [`configuration-by-question-jour.csv`](configuration-by-question-jour.csv), built by [`build_td3_replay.py`](build_td3_replay.py) |
| Supporting tables | tokens [`token-audit.csv`](token-audit.csv) (Maya); cost per call [`cost-per-call.csv`](cost-per-call.csv), [`cost-method.md`](cost-method.md), [`build_cost.py`](build_cost.py) (Marc); outcomes [`configuration-outcomes.csv`](configuration-outcomes.csv), [`configuration-outcomes.md`](configuration-outcomes.md) (Mohamed); historical table [`configuration-comparison.csv`](configuration-comparison.csv), [`check_td3.py`](check_td3.py), [`yasmine-integration.md`](yasmine-integration.md) (Yasmine) |
| Decision (Step 2) | [`decision.md`](decision.md) (prices of the day and modified case; validated by Mohamed Diawara); first version at the kit prices by Raphaël: [`decision-historique-prix-kit.md`](decision-historique-prix-kit.md) |
| Tipping point, uncertainty, limits (Step 3) | [`analysis.md`](analysis.md) |
| Three slides | [`slides.pptx`](slides.pptx), [`slides.pdf`](slides.pdf); French oral support in 6 slides: [`slides-fr-6slides.pptx`](slides-fr-6slides.pptx), script [`script-oral-fr.md`](script-oral-fr.md) |
| Modified case of the day (Step 5) | instructions [`modified-case-en.md`](modified-case-en.md); analysis [`modified-case.md`](modified-case.md); tables [`modified-case-comparison.csv`](modified-case-comparison.csv), [`modified-case-by-question.csv`](modified-case-by-question.csv) |
| Each figure of slide 3 linked to its evidence (Step 6) | [`slide3-sources.md`](slide3-sources.md) |
| Sources and limits of the data | [`README_SOURCES.md`](README_SOURCES.md) |
| Cross-review | `review-A.md`, `review-B.md`, `review-C.md`: **to be added** (reviewers, what was recomputed, what was found, what was fixed) |
| Demonstration video (one call, the verdict, the vote) | **to be added** |
