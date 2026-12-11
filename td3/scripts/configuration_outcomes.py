"""TD 3 - outcomes of the five configurations (Mohamed Diawara).

Replays the TD 1 traces and the TD 2 vote and routing results; no model call is made.
For each configuration: model calls (retries included), correct answers, wrong values
delivered, abstentions and missing answers on the twenty questions C01-C20.

    python3 td3/scripts/configuration_outcomes.py          # check mode: recompute and compare with the CSVs
    python3 td3/scripts/configuration_outcomes.py --write  # rewrite the two CSVs

Inputs (read-only):
  td1/results/traces-td1.csv               one row per HTTP attempt (106 rows)
  td2/A-quorum/questions-td1.json            question type of C01-C20
  td2/reports/td2-task-A-comparison.csv    2-of-3 and 3-of-5 decisions (Pair A, vote_k_sur_n)
  td2/C-routing/atelier-routage-adapted.py    routing rule pairC-v2.2 (choose())
Costs are not computed here (see cost-per-call.csv); this file gives the counts they multiply.
"""
import argparse, csv, importlib.util, io, json, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent.parent / "results" / "configuration-outcomes.csv"
DETAIL = Path(__file__).resolve().parent.parent / "results" / "configuration-outcomes-by-question.csv"

M120, M20 = "openai/gpt-oss-120b", "openai/gpt-oss-20b"
QWEN, COH, DOTS = "qwen/qwen3.8-27b", "cohere/north-mini-code:free", "dots-studio/dots-3-note-preview:free"
PANEL3 = [M120, COH, QWEN]                     # fixed 2-of-3 panel (TD 2)
PANEL5 = [M120, M20, COH, QWEN, DOTS]          # 3-of-5 panel
# Ranking by dated paid price of the same model (Groq Developer, 2026-10-05, methode-cout-en):
# 20b 0.075/0.30 < 120b 0.15/0.60 < qwen 0.80/4.00. Cohere and Dots: no paid route of the
# exact same model is documented, so they cannot be ranked by API-equivalent cost (N/A).
PRICE_RANK = [M20, M120, QWEN]
RESOURCE_MODEL = {"dots-3-note-free": DOTS, "north-mini-code-free": COH, "qwen3.8-27b-groq-free": QWEN,
                  "gpt-oss-20b-groq-free": M20, "gpt-oss-120b-groq-free": M120,
                  "gpt-oss-20b-groq-dev": M20, "gpt-oss-120b-groq-dev": M120}
TYPE_PART = {"period": "F1", "product list": "F3", "age on a reference date": "F2",
             "age at the time of the order": "F2b"}


def family(qtype):
    """TD 1 family used in the five-model summary: period, product, age, combined."""
    if "+" in qtype:
        return "combined"
    return {"period": "period", "product list": "product"}.get(qtype, "age")


def load():
    rows = list(csv.DictReader(open(ROOT / "td1/results/traces-td1.csv", encoding="utf-8")))
    calls = defaultdict(int)          # HTTP attempts per (model, case), retries included
    final = {}                        # last attempt per (model, case): it settles the verdict
    for r in rows:
        key = (r["model_requested"], r["case_id"])
        calls[key] += 1
        if key not in final or int(r["attempts"]) > int(final[key]["attempts"]):
            final[key] = r
    qs = json.load(open(ROOT / "td2/A-quorum/questions-td1.json", encoding="utf-8"))["questions"]
    qtype = {q["id"]: q["type"] for q in qs}
    votes = {r["case_id"]: r for r in csv.DictReader(open(ROOT / "td2/reports/td2-task-A-comparison.csv", encoding="utf-8"))}
    return rows, calls, final, qtype, votes


def outcome(verdict):
    return {"correct": "correct", "incorrect": "wrong"}.get(verdict, "no_answer")


def load_rule():
    spec = importlib.util.spec_from_file_location("routing", ROOT / "td2/C-routing/atelier-routage-adapted.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build():
    rows, calls, final, qtype, votes = load()
    cases = sorted(qtype)
    detail = []   # one row per (configuration, case)

    def add(conf, case, models, n_calls, result, delivered, note=""):
        detail.append({"configuration": conf, "case_id": case, "family": family(qtype[case]),
                       "models_called": "; ".join(models), "model_calls": n_calls,
                       "outcome": result, "value_delivered": delivered,
                       "reference": final[(M120, case)]["reference"], "note": note})

    # 1. Cheapest single model correct on the whole family (per family, priced models only)
    chosen = {}
    for fam in ("period", "product", "age", "combined"):
        fam_cases = [c for c in cases if family(qtype[c]) == fam]
        for m in PRICE_RANK:
            if all(final[(m, c)]["verdict"] == "correct" for c in fam_cases):
                chosen[fam] = m
                break
    for c in cases:
        m = chosen[family(qtype[c])]
        r = final[(m, c)]
        add("1-cheapest-correct-per-family", c, [m], calls[(m, c)], outcome(r["verdict"]), r["value"],
            f"cheapest priced model correct on all '{family(qtype[c])}' cases")

    # 2. Best single model: gpt-oss-120b (20/20 in TD 1)
    for c in cases:
        r = final[(M120, c)]
        add("2-best-single-gpt-oss-120b", c, [M120], calls[(M120, c)], outcome(r["verdict"]), r["value"])

    # 3-4. Quorums: every panel model is called, retries included; decision from Pair A
    for conf, panel, col in (("3-quorum-2-of-3", PANEL3, "panel_2of3"), ("4-quorum-3-of-5", PANEL5, "panel_3of5")):
        for c in cases:
            v = votes[c]
            res = {"correct": "correct", "wrong": "wrong", "abstain": "abstention"}[v[col + "_outcome"]]
            add(conf, c, panel, sum(calls[(m, c)] for m in panel), res,
                v[col + "_value"] if res != "abstention" else "", f"{v[col + '_votes']} votes")

    # 5. Routing rule pairC-v2.2, replayed with all TD 1 resources available
    rule = load_rule()
    for use in ("dashboard", "customer"):
        conf = f"5-routing-rule-{use}"
        for c in cases:
            fam = "+".join(TYPE_PART[p.strip()] for p in qtype[c].split("+"))
            req = {"family": fam, "use": use, "can_wait": True, "deadline_minutes": 60, "budget": 0.0}
            d = rule.choose(req, rule.RESOURCES)
            m = RESOURCE_MODEL[d["resource"]]
            rung = int(d["checks"]["id"].rsplit("-", 1)[1])   # pairC-v2.2-rung-N
            r = final[(m, c)]
            if rung == 1:
                # rung 1 (F1/F3, customer): 2-of-3 quorum of the three cheapest available level-1 models
                pool = [x for x in rule.RESOURCES if x["available"] and x["cash"] == 0 and x["level"] >= 1
                        and x["id"] in ("dots-3-note-free", "north-mini-code-free", "qwen3.8-27b-groq-free", "gpt-oss-20b-groq-free")]
                pool = [RESOURCE_MODEL[x["id"]] for x in sorted(pool, key=lambda x: (x["allocation"], x["level"], x["id"]))[:3]]
                vals = [final[(p, c)]["value"] for p in pool if final[(p, c)]["value"] != ""]
                best = max(set(vals), key=vals.count) if vals else ""
                ok = vals.count(best) >= 2
                res = ("correct" if best == r["reference"] else "wrong") if ok else "abstention"
                add(conf, c, pool, sum(calls[(p, c)] for p in pool), res, best if ok else "",
                    "rung 1: format check + 2-of-3 quorum")
            elif rung >= 2:
                # rung 2-3: the deterministic reference query is the check (no model call);
                # a value that differs from it is not delivered
                res = "correct" if r["verdict"] == "correct" else "abstention"
                add(conf, c, [m], calls[(m, c)], res, r["value"] if res == "correct" else "",
                    "rung 2: format check + deterministic reference (SQL, no model call)")
            else:
                add(conf, c, [m], calls[(m, c)], outcome(r["verdict"]), r["value"], "rung 0: format check only")

    # summary
    labels = {
        "1-cheapest-correct-per-family": "Cheapest single model correct on the whole family: per family, the cheapest model by dated paid price (20b < 120b < Qwen) that is correct on every case of that family",
        "2-best-single-gpt-oss-120b": "Best single model: gpt-oss-120b alone (20/20 in TD 1)",
        "3-quorum-2-of-3": "Fixed 2-of-3 quorum: gpt-oss-120b, north-mini-code, qwen3.8-27b (Pair A vote_k_sur_n)",
        "4-quorum-3-of-5": "3-of-5 quorum: the five models (Pair A vote_k_sur_n)",
        "5-routing-rule-dashboard": "Routing rule pairC-v2.2, use = dashboard: one model per question; deterministic reference on F2b",
        "5-routing-rule-customer": "Routing rule pairC-v2.2, use = customer: 2-of-3 quorum on F1/F3, deterministic reference on age families",
    }
    summary = []
    for conf, label in labels.items():
        d = [x for x in detail if x["configuration"] == conf]
        count = lambda o: sum(x["outcome"] == o for x in d)
        models = sorted({m for x in d for m in x["models_called"].split("; ")})
        n_calls = sum(x["model_calls"] for x in d)
        attempts = sum(len(x["models_called"].split("; ")) for x in d)
        summary.append({"configuration": conf, "definition": label, "models": "; ".join(models),
                        "questions": len(d), "model_calls": n_calls, "retries": n_calls - attempts,
                        "calls_per_question": round(n_calls / len(d), 2),
                        "correct": count("correct"), "wrong_delivered": count("wrong"),
                        "abstentions": count("abstention"), "no_answer": count("no_answer"),
                        "deterministic_checks": sum("deterministic reference" in x["note"] for x in d),
                        "nature": "replay of TD 1 traces (real calls of the pilot run); not consumption of the day"})
    return summary, detail


def to_csv(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true", help="rewrite the CSVs instead of checking them")
    args = ap.parse_args()
    summary, detail = build()
    files = {OUT: to_csv(summary), DETAIL: to_csv(detail)}
    if args.write:
        for p, text in files.items():
            p.write_text(text, encoding="utf-8")
            print("written", p.relative_to(ROOT))
    else:
        bad = [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        for p in files:
            print(("DIFF " if p in bad else "OK   ") + str(p.relative_to(ROOT)))
        if bad:
            sys.exit("FAIL: committed CSV differs from the recomputation (run with --write if intended)")
    print()
    for s in summary:
        print(f"{s['configuration']:<32} calls {s['model_calls']:>3} ({s['calls_per_question']}/q, retries {s['retries']})"
              f"  correct {s['correct']:>2}  wrong {s['wrong_delivered']}  abstain {s['abstentions']}  no answer {s['no_answer']}")


if __name__ == "__main__":
    main()
