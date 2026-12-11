# TD 3 — Outcomes of the five configurations

Author: Mohamed Diawara. Deliverable: [`../results/configuration-outcomes.csv`](../results/configuration-outcomes.csv) (one line per configuration) and [`../results/configuration-outcomes-by-question.csv`](../results/configuration-outcomes-by-question.csv) (one line per configuration and question, to answer "which line shows it").

**Nature: replay.** No model was called in TD 3. Every count comes from the TD 1 traces ([`td1/results/traces-td1.csv`](../../td1/results/traces-td1.csv), 106 HTTP attempts, all `nature=real`), the TD 2 vote decisions ([`td2/reports/td2-task-A-comparison.csv`](../../td2/reports/td2-task-A-comparison.csv), Pair A's `vote_k_sur_n`) and the TD 2 routing rule ([`td2/C-routing/atelier-routage-adapted.py`](../../td2/C-routing/atelier-routage-adapted.py), policy `pairC-v2.2`). A replayed line keeps the counters of the pilot run; it is not consumption of the day.

Re-run and check (read-only): `python3 td3/scripts/configuration_outcomes.py` — recomputes both CSVs and exits with an error if they differ (`--write` to regenerate).

## Result on the 20 questions (C01–C20)

| Configuration | Models called | Model calls (retries) | Calls / question | Correct | Wrong delivered | Abstentions |
|---|---|---:|---:|---:|---:|---:|
| 1. Cheapest single model correct on the whole family | gpt-oss-20b (period, product, combined), gpt-oss-120b (age) | 21 (1) | 1.05 | 20 | 0 | 0 |
| 2. Best single model | gpt-oss-120b | 20 (0) | 1.00 | 20 | 0 | 0 |
| 3. 2-of-3 quorum | 120b, north-mini-code, qwen3.8-27b | 65 (5) | 3.25 | 16 | **1 (C09)** | 3 (C10, C15, C17) |
| 4. 3-of-5 quorum | the five models | 106 (6) | 5.30 | 17 | 0 | 3 (C08, C09, C10) |
| 5a. Routing rule, use = dashboard | dots (F1/F3), 120b (F2, combined), 20b (F2b) | 20 (0) | 1.00 | 20 | 0 | 0 |
| 5b. Routing rule, use = customer | 2-of-3 quorum dots/north/qwen on F1/F3; 120b or 20b + deterministic reference on age families | 41 (1) | 2.05 | 20 | 0 | 0 |

No configuration has a "no answer" line: the 429 errors were all recovered on attempt 2, and Cohere's invalid SQL on C11 did not change the 2-of-3 or 3-of-5 decision.

## How each line is counted

- **Model calls** = every HTTP attempt in the traces for the models the configuration consults, retries included (a quorum counts every model queried). The deterministic reference used as a check by the routing rule is a SQL query, not a model call: it is counted in `deterministic_checks`, not in `model_calls`.
- **Outcome** = the last attempt settles the verdict. `correct` = value equal to the reference; `wrong_delivered` = a value is delivered and differs from the reference; `abstention` = no consensus, or a value rejected by the deterministic reference (not delivered).
- **Configuration 1** ranks models by the dated paid price of the same model (Groq Developer, 5 October 2026: 20b 0.075/0.30 < 120b 0.15/0.60 < Qwen 0.80/4.00 USD per million tokens). North-mini-code and Dots are also correct on period and product, but no paid route of the exact same model is documented: they cannot be ranked by API-equivalent cost (N/A), although their real spend is 0.
- **Configuration 5** calls `choose()` of policy `pairC-v2.2` for each question with all TD 1 resources available. The dashboard use checks the format only (deterministic reference on F2b); the customer use adds a 2-of-3 quorum on F1/F3 and replaces it by the deterministic reference on age families.

## Limits

- **20 questions are an observation of the exercise**, not an error rate: they give no general error rate, no permanent ranking and no error bound guaranteed by a quorum.
- **Configurations 1 and 5 were chosen after seeing these same 20 answers** (in-sample). Their 20/20 shows that the choice fits the observed traces, not that it would hold on new questions.
- The routing rule's 20/20 on age families relies on the deterministic reference: a wrong model value would be **rejected (abstention)**, not corrected. That check needs a reference query for each question template.
- Costs are not in this file: they multiply these counts by the dated prices (see `../results/cost-per-call.csv` and the final comparison table).
