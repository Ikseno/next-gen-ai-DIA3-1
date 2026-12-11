# TD 3 - Use case and recommendation (first version, kit prices)

> **Superseded** by [`../analysis/decision.md`](../analysis/decision.md), which uses the prices of the day (2 December 2026) and treats the modified case. Kept as the first decision, at the kit prices of 5 October 2026.

Author: Raphael Delavictoire (DIA3). Nature: **replay** of the TD 1 traces, no model called in TD 3.

Inputs:
- Outcomes: [`../results/configuration-outcomes.csv`](../results/configuration-outcomes.csv) and [`../results/configuration-outcomes-by-question.csv`](../results/configuration-outcomes-by-question.csv) (Mohamed).
- Tokens: [`../results/token-audit.csv`](../results/token-audit.csv) (Maya) and [`../../td1/results/traces-td1.csv`](../../td1/results/traces-td1.csv).
- Routing rule: [`../../td2/C-routing/routing-rule-C.md`](../../td2/C-routing/routing-rule-C.md) (policy `pairC-v2.2`).
- Prices: Groq Developer, read 5 October 2026 (USD per million tokens, input / output): gpt-oss-20b 0.075 / 0.30, gpt-oss-120b 0.15 / 0.60, qwen3.8-27b 0.80 / 4.00. North-mini-code and Dots have no documented paid route of the same model: **N/A**.

> Checked against Marc's [`../results/cost-per-call.csv`](../results/cost-per-call.csv): the call costs below are API-equivalent costs recomputed from the traces with the prices above (kit prices of 5 October 2026). The table at the prices of the day (2 December 2026) is [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv); the updated decision is [`../analysis/decision.md`](../analysis/decision.md).

## 1. Use case

**A revenue figure shown to a customer**, for example "revenue of customers aged 25 on 2026-12-01" in a client portal.

The answer is one integer (euro cents, excluding VAT): correct answers are identical, so votes and exact checks are possible.

## 2. Consequences of a wrong answer

- A wrong figure looks exactly like a right one. The customer compares it with their own tool, sees the gap and loses trust in every other figure.
- Complaint, manual correction by an analyst, possible commercial loss.
- Not delivering (abstention) is cheap: the portal shows "figure being verified" and an analyst answers.

| Event | Cost used (Lecture 3 values) |
|---|---|
| Wrong figure delivered (E) | 200 USD |
| Abstention | 2 USD |

## 3. Results of our configurations (20 questions, C01 to C20)

Real spend is **0 USD only where it is proven**: OpenRouter `:free` calls (native cost in the trace) and calls refused before any answer. For accepted Groq calls, no dated proof of the plan used is in the repository, so real spend is **N/A** (see [`../results/configuration-comparison.csv`](../results/configuration-comparison.csv)). The API-equivalent cost is kept in a separate column and never added to it.

| Configuration | Model calls (retries) | Costed calls / answered calls | Right / Wrong / Abstention | API-equivalent cost per question (USD) |
|---|---:|---:|---:|---:|
| 1. Cheapest model correct on the family (20b, 120b on age) | 21 (1) | 20 / 20 | 20 / 0 / 0 | 0.000167 |
| 2. Best single model: gpt-oss-120b | 20 (0) | 20 / 20 | 20 / 0 / 0 | 0.000251 |
| 3. Quorum 2-of-3 (120b, north, qwen) | 65 (5) | 40 / 60 | 16 / **1** / 3 | 0.001308 (incomplete, north N/A) |
| 4. Quorum 3-of-5 (five models) | 106 (6) | 60 / 100 | 17 / 0 / 3 | 0.001439 (incomplete, north and dots N/A) |
| 5a. Routing rule, use = dashboard | 20 (0) | 10 / 20 | 20 / 0 / 0 | 0.000154 (incomplete, dots N/A) |
| **5b. Routing rule, use = customer** | 41 (1) | 20 / 40 | **20 / 0 / 0** | 0.000597 (incomplete, north and dots N/A) |

Counting rules: every HTTP attempt counts (retries and quorum members included), an HTTP 429 refused before any answer costs 0, we divide by the 20 questions asked, reasoning tokens are already included in `tokens_completion` (not added twice).

## 4. Total cost per question

```
total = API-equivalent call cost per question
      + (wrong / 20) x 200 USD
      + (abstentions / 20) x 2 USD
```

| Configuration | Calls | Errors | Abstentions | **Total (USD)** |
|---|---:|---:|---:|---:|
| 1. Cheapest per family | 0.000167 | 0 | 0 | **0.0002** |
| 2. gpt-oss-120b alone | 0.000251 | 0 | 0 | **0.0003** |
| 3. Quorum 2-of-3 | 0.001308 + N/A | 10.00 | 0.30 | **10.30** |
| 4. Quorum 3-of-5 | 0.001439 + N/A | 0 | 0.30 | **0.30** |
| 5b. Routing rule, customer | 0.000597 + N/A | 0 | 0 | **0.0006** |

The call cost is negligible: **the decision is driven by errors and abstentions**, not by the price of tokens.

## 5. Decision

**Recommended configuration: routing rule `pairC-v2.2`, use = customer (line 5b).**

- **F1 (period) and F3 (product list):** 2-of-3 quorum among dots, north, qwen, gpt-oss-20b. These are four different makers, so any three models are three distinct families.
- **F2 / F2b (age questions, and any combination containing an age condition):** the model value is accepted only if it equals the **deterministic reference query** (age window `date(ref,'-26 years') < birth_date <= date(ref,'-25 years')`, or age at `order_date` for F2b). If it differs, the figure is not delivered (abstention).

Why not the other configurations:
- **Quorum 2-of-3 (line 3):** it delivered a wrong figure on C09 (north and qwen both returned 0, reference 487 980). That single error costs 200 USD, 50 times our whole call budget. It also abstains 3 times.
- **Quorum 3-of-5 (line 4):** no error, but 3 abstentions (C08, C09, C10) and the most expensive configuration (106 calls). On age questions the models share the same wrong values (C08: 25 920, C10: 119 410), so adding voters does not add information.
- **gpt-oss-120b alone or cheapest per family (lines 1 and 2):** 20/20 and cheaper, but **no check at all**: a wrong value would go straight to the customer. These lines were also chosen after seeing the same 20 answers (in-sample).

## 6. Tipping point

Line 2 (120b alone) vs line 5b (routing, customer): both had 0 error on the 20 questions, so what moves is the **true error rate p** of 120b on new questions. The check of 5b catches the errors that 120b alone would deliver:

```
0.000251 + p x 200 = 0.000597
p = 0.000346 / 200 = 0.00017 %
```

As soon as 120b is wrong more than about **once in 580 000 questions**, line 5b is cheaper. With a 200 USD error, the check pays for itself.

Line 2 vs line 3: the 2-of-3 quorum is more expensive in calls **and** makes more errors on our data. There is **no tipping point**: it never wins.

## 7. Required checks (in order)

1. **Format** (code): one integer, euro cents, excluding VAT. Missing value is rejected, never replaced by 0.
2. **Meaning** (code): the question is classified into a known family. An age question without a reference date is sent back for clarification. Any unknown family abstains.
3. **Correctness:** quorum 2-of-3 of three distinct families on F1/F3; deterministic reference on age families. A query that keeps no row abstains instead of returning 0 (C09 and C11 cause).
4. **Weekly sampling:** a person reruns an exact query on a sample of delivered figures, including F1/F3 where the quorum is the only check.
5. A check error **blocks delivery**, and the fallback model is checked like the first one.

## 8. Limits

- **Small sample:** 0 wrong out of 20 still allows a real error rate up to **16.1 %** (95 % Wilson interval, z = 1.96). Rule of three: up to about 3/20 = 15 %.
- **In-sample choice:** the routing rule was written after seeing these 20 answers. Its 20/20 shows it fits the traces, not that it holds on new questions.
- **Reference queries needed:** the deterministic reference only exists for the question templates we wrote. A new age template needs a new reference query before going live.
- **Incomplete costs:** north and dots have no paid route of the same model, so lines 3, 4, 5a and 5b have N/A calls. Their real spend is 0 only for the OpenRouter `:free` calls; N/A for the Groq calls (no dated plan proof).
- **Cost hypotheses:** 200 USD per error and 2 USD per abstention are assumptions. The ranking would only change if an error cost less than a few cents.
- **Replay:** the counters are those of the TD 1 pilot run, not consumption of the day.

## 9. Trade-off summary

| Use | Configuration | Why |
|---|---|---|
| Internal dashboard (error = manual fix) | 5a routing, format check only | cheapest, 20/20, low stakes |
| **Customer figure (our case)** | **5b routing: quorum on F1/F3, deterministic reference on age** | **0 error, 0 abstention, cost per question 0.0006 USD** |
| Payout, health, legal | deterministic reference + human review | an error costs far more than any check |
