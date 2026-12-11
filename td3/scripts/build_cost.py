#!/usr/bin/env python3
"""TD3 - Marc: API-equivalent cost per trace row. Reads traces-td1.csv, writes cost-per-call.csv and prints a summary.
Usage (from the repository root): python3 td3/scripts/build_cost.py td1/results/traces-td1.csv td3/results/cost-per-call.csv"""
import csv, sys
from decimal import Decimal as D
src, dst = sys.argv[1], sys.argv[2]
# USD excl. tax per million tokens
# Set A: kit methode-cout-en (Groq Developer, checked 5 Oct 2026, source console.groq.com/docs/models)
A = {"openai/gpt-oss-120b": (D("0.15"), D("0.60")), "openai/gpt-oss-20b": (D("0.075"), D("0.30")),
     "qwen/qwen3.8-27b": (D("0.80"), D("4.00"))}
# Set B: prices of the day, td3/data/day-prices.csv (Groq Developer, dated 2026-12-02, distributed with the session)
B = {"openai/gpt-oss-120b": (D("0.33"), D("0.71")), "openai/gpt-oss-20b": (D("0.17"), D("0.36")),
     "qwen/qwen3.8-27b": (D("0.80"), D("4.00"))}
def cost(p, i, o): return (D(i) * p[0] + D(o) * p[1]) / D(1000000)
rows = list(csv.DictReader(open(src, encoding="utf-8")))
out = []
for r in rows:
    m = r["model_requested"]; tp, tc = r["tokens_prompt"].strip(), r["tokens_completion"].strip()
    st = r["http_status"].strip()
    # output tokens: reasoning is already inside tokens_completion whenever both are present (reasoning <= completion on every such row)
    if m not in A:
        status, a, b = "N/A_no_exact_paid_route", "N/A", "N/A"
    elif tp and tc:
        status, a, b = "complete", cost(A[m], tp, tc), cost(B[m], tp, tc)
    elif st == "429":
        status, a, b = "zero_http_refusal_no_tokens", D(0), D(0)
    else:
        status, a, b = "N/A_missing_tokens", "N/A", "N/A"
    if r["cost_native"].strip() != "":
        real, basis = r["cost_native"].strip(), "native cost supplied by the provider in the trace"
    elif r["provider"] == "groq":
        real, basis = "N/A", "Groq plan used not evidenced (no dated plan proof in repo)"
    else:
        real, basis = "N/A", "no native cost and no plan evidence"
    f = lambda x: x if isinstance(x, str) else format(x.quantize(D("0.0000001")), "f")
    out.append({"cell_id": r["cell_id"], "case_id": r["case_id"], "provider": r["provider"], "model_requested": m,
        "date_utc": r["date_utc"], "http_status": st, "attempts": r["attempts"], "verdict": r["verdict"],
        "tokens_prompt": tp, "tokens_completion": tc, "tokens_reasoning_info_only": r["tokens_reasoning"].strip(),
        "api_equiv_usd_kit_prices_2026-10-05": f(a), "api_equiv_status": status,
        "api_equiv_usd_day_prices_2026-12-02": f(b),
        "real_spend_usd": real, "real_spend_basis": basis})
w = csv.DictWriter(open(dst, "w", newline="", encoding="utf-8"), fieldnames=list(out[0]))
w.writeheader(); w.writerows(out)
# summary
from collections import OrderedDict
S = OrderedDict()
for o in out:
    s = S.setdefault(o["model_requested"], dict(calls=0, ok=0, ref=0, pin=0, pout=0, a=D(0), b=D(0), known=0, na=0))
    s["calls"] += 1
    if o["tokens_prompt"]: s["pin"] += int(o["tokens_prompt"]); s["pout"] += int(o["tokens_completion"])
    if o["http_status"] == "429": s["ref"] += 1
    if o["api_equiv_status"].startswith("N/A"): s["na"] += 1
    else:
        s["known"] += 1; s["a"] += D(o["api_equiv_usd_kit_prices_2026-10-05"]); s["b"] += D(o["api_equiv_usd_day_prices_2026-12-02"])
print("model | calls | 429 | known/total | in | out | A(5 Oct kit) | B(2 Dec day)")
tot = [0] * 4
for m, s in S.items():
    print(m, s["calls"], s["ref"], f'{s["known"]}/{s["calls"]}', s["pin"], s["pout"], format(s["a"], "f"), format(s["b"], "f"))
print("total calls", len(out), "429:", sum(o["http_status"] == "429" for o in out))
