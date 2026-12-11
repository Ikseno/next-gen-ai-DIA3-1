# TD 3 - Cost method and per-call costs (Marc)

Scope: price every call of our own TD 1 traces (`TD1/results/traces-td1.csv`, 106 rows, 5 models, run on 2026-10-21, `nature=real`). No model was called again. Output: `cost-per-call.csv` (one line per trace row), produced by `build_cost.py` (`python3 build_cost.py TD1/results/traces-td1.csv TD3/cost-per-call.csv`).

All amounts exclude tax, in USD per million tokens. Real spend and API-equivalent cost are in separate columns and are never added.

## 1. Prices used, dated and sourced

| Model | Billed route | Input | Output | Date | Source |
|---|---|---:|---:|---|---|
| `openai/gpt-oss-120b` | Groq Developer | 0.15 | 0.60 | 2026-10-05 | kit `methode-cout-en`, Groq model catalogue |
| `openai/gpt-oss-20b` | Groq Developer | 0.075 | 0.30 | 2026-10-05 | same |
| `qwen/qwen3.8-27b` | Groq Developer | 0.80 | 4.00 | 2026-10-05 | same |
| `cohere/north-mini-code:free` | none documented for this exact model | N/A | N/A | 2026-10-14 | kit (OpenRouter catalogue: free route only) |
| `dots-studio/dots-3-note-preview:free` | none documented for this exact model | N/A | N/A | 2026-10-14 | same |

**Scenario column (not the main figure).** A third-party price tracker (pricingsaas.com, Groq diff of week 50) reports a Groq increase detected on 2026-12-01: gpt-oss-120b 0.33 / 0.71, gpt-oss-20b 0.17 / 0.36; qwen3.8-27b unchanged. I could not check Groq's own page from here, so these prices are kept in a separate column named `..._scenario_prices_2026-12-01_unverified`. If the prices published for the session differ, change the two dictionaries at the top of `build_cost.py` and rerun.

**Update, 11 December 2026.** The official price file of the session, [`day-prices.csv`](day-prices.csv) (price date 2026-12-02, source https://console.groq.com/docs/models), gives the same values: gpt-oss-120b 0.33 / 0.71, gpt-oss-20b 0.17 / 0.36, qwen3.8-27b unchanged. These are the prices of the day used in [`configuration-comparison-jour.csv`](configuration-comparison-jour.csv); the column name of `cost-per-call.csv` is kept for traceability.

The runs happened on 2026-10-21, close to the 5 October prices of the kit, so those stay the reference column.

## 2. Formula and token rules

`API-equivalent = (input_tokens x input_price + output_tokens x output_price) / 1,000,000`

- Input tokens = `tokens_prompt`. Output tokens = `tokens_completion`.
- `tokens_reasoning` is information only: on all 80 rows where both counters exist, reasoning <= completion, so reasoning is already inside completion and is **not** added (adding it would double count).
- Qwen rows (25) have no `tokens_reasoning` value. I assume, as for the other Groq models, that `tokens_completion` is the billed output. This is an assumption, not a measurement.
- Plain text, no context cache, no separately billed tool: assumed, not checked.

## 3. Special rows

- **6 HTTP 429 rows** (1 for gpt-oss-20b on C20, 5 for qwen on C16-C20): the provider refused the request before answering, so no tokens exist. API-equivalent is set to **0** with status `zero_http_refusal_no_tokens`, following Lecture 3 (an HTTP refusal costs 0; a network error with no token count would be N/A). If the grader reads the kit method strictly (empty counter = N/A), the coverage of those two models becomes 19/20-ish instead of 21/21 and 25/25 -> 20/25; I kept the lecture rule but the status column lets you switch.
- **Retries** are counted as calls: gpt-oss-20b has 21 rows for 20 questions, qwen has 25 rows for 20 questions.
- **cohere and dots**: no exact paid price, so API-equivalent is N/A for all 40 rows. Any configuration that uses them has a total N/A; report it with coverage (known calls / total calls) and label any partial sum as a subtotal.

## 4. Real spend

- OpenRouter `:free` rows (40): the trace carries `cost_native = 0` supplied by the provider, so real spend = 0.
- Groq rows (66): `cost_native` is empty and I found no dated proof of the plan used. Real spend is therefore **N/A**, not 0. It can become 0 only with evidence (screenshot or page of the Groq console showing the Free plan, with date). The 429 messages show two different Groq organisations (one for gpt-oss-20b, another for qwen), so each member's account needs its own proof. A 429 message mentioning `on_demand` is not proof of the plan.

## 5. Results per model (21 Oct traces)

| Model | Rows | HTTP 429 | Input tokens | Output tokens | API-equivalent (5 Oct prices) | Coverage | Real spend |
|---|---:|---:|---:|---:|---:|---|---|
| gpt-oss-120b | 20 | 0 | 12,814 | 5,175 | 0.0050271 USD | 20/20 | N/A |
| gpt-oss-20b | 21 | 1 | 12,814 | 5,530 | 0.0026200 USD | 21/21 | N/A |
| qwen3.8-27b | 25 | 5 | 12,598 | 2,761 | 0.0211224 USD | 25/25 | N/A |
| cohere north-mini-code | 20 | 0 | 11,194 | 2,848 | N/A | 0/20 | 0 USD |
| dots-3-note-preview | 20 | 0 | 11,858 | 2,729 | N/A | 0/20 | 0 USD |

Scenario (1 Dec prices, unverified): gpt-oss-120b 0.0079029 USD, gpt-oss-20b 0.0041690 USD, qwen unchanged.

Per question on our own 20 questions: gpt-oss-120b = 0.0050271 / 20 = 0.000251 USD. Divide a complete total by the 20 questions handled, not by the number of answers.

Hand-check: gpt-oss-120b C01, 638 in, 102 out = (638 x 0.15 + 102 x 0.60) / 1e6 = 0.0001569 USD (matches the CSV).

## 6. Limits

- These are API-equivalent costs of our own traces, not an invoice: no cache, no tools, no volume discount.
- 20 questions give an observation, not an error rate or a permanent ranking.
- The Groq plan evidence and the day's prices are still open; both change columns, not the method.
