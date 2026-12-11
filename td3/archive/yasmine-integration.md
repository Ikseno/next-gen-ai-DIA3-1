# Configuration comparison and verification — Yasmine Boukrouh

## Current status

The deliverables are `../results/configuration-comparison.csv` and `../scripts/check_td3.py`. This version is **provisional and limited to the historical TD1/TD2 batch**. It is not the final TD3 comparison. No model calls were made, and no other team member's inputs were modified.

The [final assignment](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html), pack `2026-12-10-students-6`, requires the data distributed on 11 December: updated prices for two routes, traces for an additional model, and a modified case. Required configurations include the day model alone and the 120B/20B/day-model quorum, alongside the TD2 quorum and routing rule. The historical 3-of-5 quorum is optional. The six rows of this file cover the five configurations of the initial work allocation, with two routing uses, at the kit prices. **Update:** the session-day inputs are integrated in [`../results/configuration-comparison-jour.csv`](../results/configuration-comparison-jour.csv) and the modified case in [`../results/modified-case-comparison.csv`](../results/modified-case-comparison.csv), both rebuilt by `python3 td3/scripts/build_td3_replay.py`.

The table follows the [official template](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/templates/configuration-comparison-en.csv), adding retries, deterministic checks, coverage and integration status. The historical prices are explicitly labelled and must not be presented as the session-day prices.

## Commands from the repository root

```powershell
python td3/scripts/check_td3.py --write
python td3/scripts/check_td3.py
python -m unittest discover -s td3/scripts -p test_check_td3.py
```

The first command regenerates only Yasmine's comparison table. The second recomputes and compares without writing: a mismatch or inconsistent input produces exit code 1. `--require-complete` currently returns 2 because the historical analysis does not satisfy the official session-day requirements. A normal successful check validates the draft's consistency, not submission completeness.

## Verification rules

- The 106 TD1 rows represent HTTP attempts, not 106 questions. The join key is `(provider, model_requested, case_id, attempts)`. Duplicate keys are rejected.
- The final attempt determines the answer, while every selected attempt contributes to calls, tokens and costs. The audit distinguishes 100 final cells and 6 retries.
- Mohamed's detailed results are checked against independent references. Votes are recounted without using the reference to select an answer. Abstentions cannot deliver a value.
- Detailed rows must reconcile with the summaries: questions, calls, retries, correct answers, errors, abstentions and deterministic checks. Configurations are alternatives: their consumption must not be added together.
- `tokens_completion` includes reasoning tokens on the Groq routes used here. `tokens_reasoning` is never added a second time.
- Token columns sum known counters. Coverage and missing counters remain visible: a missing counter is not a measured zero.
- An HTTP 401/403/404/429 refusal without token counters counts as an attempt with zero cost, supported by its status. A network error without a status or counters remains N/A.
- An API-equivalent total is available only when every included attempt can be costed. Otherwise the total and per-question cost are N/A, with a separately labelled known subtotal. API coverage is `costed_attempts / known_usage_attempts`.
- Actual spend uses `cost_native` or dated evidence of the free plan. A missing native cost is not replaced with an unsupported zero. API equivalents and actual spend are never added together.
- `elapsed_seconds` sums attempt latencies; it is not parallel wall-clock time. Deterministic SQL, human review and infrastructure costs are not measured here.
- `nature=real` describes the source traces. The table reconstructs historical consumption offline; it does not represent spending on 11 December.

## Team inputs

**Available and integrated:** Mohamed's `../results/configuration-outcomes.csv` and `../results/configuration-outcomes-by-question.csv`, Maya's `../results/token-audit.csv`, Marc's `../results/cost-per-call.csv` and `../analysis/cost-method.md`, the TD1 traces and references, and the TD2 decisions and routing policy. Inputs were retrieved at commit `b4c0c66`. Additional verification of Mohamed's outputs: `python td3/scripts/configuration_outcomes.py`.

**Still missing from this integration:** the official session-day model, prices and modified case. The costed API equivalents currently use only the historical kit prices of **5 October 2026**, matching Marc's main column. His 1 December scenario is explicitly unverified and is excluded from the main comparison.

Adapters read Maya's and Marc's published formats without changing their files. Inconsistent data causes an explicit error. The initial canonical interfaces below are also supported for future file versions.

### Maya's audit: one row per model

The published format uses `Provider`, `Model (model_requested)`, `CSV Rows`, `Sum attempts`, `HTTP 200 (known_usage)`, `HTTP 429`, `tokens_prompt` and `tokens_completion`, with a Total row and spaces in numbers. The script reconciles all five models and the grand totals: **106 HTTP attempts**, **100 responses with counters**, **6 HTTP 429 refusals**, **61,278 input tokens**, and **19,043 output tokens**. `Sum attempts = 112` adds the attempt indices 1 and 2; it is not a call count. Known reasoning tokens total 6,621 but are not added to the 19,043 output tokens. Missing Qwen reasoning counters remain missing measurements.

Canonical columns: `model_requested,attempts,input_tokens,output_tokens`. Here `attempts` means the number of HTTP attempts, including retries, and token columns contain known totals across all attempts. The five rows must match the five TD1 models. Additional columns may describe missing values and reasoning. The script compares the totals against the raw traces.

### Marc's costs: one row per attempt

The published format contains `api_equiv_usd_kit_prices_2026-10-05`, `api_equiv_status`, `real_spend_usd` and `real_spend_basis`. The adapter uses the exact prices documented in `../analysis/cost-method.md`: 120B 0.15/0.60, 20B 0.075/0.30, and Qwen 0.80/4.00 USD excluding tax per million tokens, with the kit's date and source. All **106 rows** are checked against the traces by key, HTTP status, timestamp, verdict and token counters.

Marc rounds each amount to **7 decimal places**. Verification reproduces that rounding for the per-call comparison, then sums recalculated amounts **without intermediate rounding**. For example, 20B totals exactly 0.00262005 USD before rounding, compared with 0.0026200 when summing its rounded rows. Small last-decimal differences do not indicate missing calls.

Actual Groq spend remains N/A without dated plan evidence, consistent with Marc's method. For the six refusals, the script uses the zero cost evidenced by HTTP 429. OpenRouter native costs are zero, but this does not establish an API-equivalent paid price for those exact models.

Canonical columns:

```text
provider,model_requested,case_id,attempts,input_price_usd_per_million,output_price_usd_per_million,api_equivalent_usd_ex_tax,actual_spend_usd_ex_tax,actual_spend_evidence,price_date,price_source
```

Keys must match the traces exactly. `attempts` identifies the individual attempt; it is not the model's total call count. Prices are in USD excluding tax per million tokens for the exact model. A usable price needs its date and source. Amounts use a decimal point; unavailable values are blank or N/A. Actual-spend evidence must identify the plan/route and its dated proof. The script recalculates costs with `Decimal` and checks supplied amounts, using an absolute tolerance of 10^-12 USD for the canonical format. Uncostable attempts remain N/A. Do not borrow the price of a similarly named model.

## Remaining integration

1. **Completed:** Maya's and Marc's files are integrated and reconciled. Two configurations have complete historical equivalents: the model selected per family costs **0.003333600 USD for 20 questions**, and 120B alone costs **0.00502710 USD for 20 questions**. The others remain N/A, with known subtotals and coverage, because no exact paid route is documented for North/Dots.
2. Add the day-model traces and the two additional required configurations. Update model selection using the session-day prices rather than the historical ranking.
3. Build the modified-case table from the supplied assumptions. The current script does not claim to simulate a case that has not been provided.
4. Provide verified figures and limitations to Alexandre for the report, and to Dorian and Raphaël for the slides and recommendation. The assignment's tipping-point and uncertainty analyses still need to be allocated within the group.

The script and this note were prepared with Codex assistance. Figures come from the traces and reproducible calculations; no other member's human validation is assumed.

## Discrepancies to address in the recommendation and slides

**Resolved:** the first decision (now [`decision-historique-prix-kit.md`](decision-historique-prix-kit.md)) stated that actual spend is zero for every configuration, while Marc lacks evidence of the Groq plan. Actual configuration totals therefore remain **N/A**. It also displays incomplete API subtotals divided by 20 in the configuration-cost column. Those values are not complete costs per question and must not be used as complete totals in a recommendation or projection. This note flags the discrepancies without changing Raphaël's deliverable or Dorian's slides.
