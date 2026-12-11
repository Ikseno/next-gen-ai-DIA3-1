"""Yasmine's offline reconciliation. Default: verify; --write: refresh comparison.

No provider calls. No changes to teammates' inputs. See yasmine-integration.md
for the cost/audit interface and the missing official session-day inputs.
"""
import argparse
import csv
import io
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TD3 = ROOT / 'td3' / 'results'
NA = {'', 'N/A', 'NA', 'null', 'None'}
# Historical snapshot documented in Marc's cost-method.md; NOT prices of the day.
KIT_PRICES = {
    'openai/gpt-oss-120b': ('0.15', '0.60'),
    'openai/gpt-oss-20b': ('0.075', '0.30'),
    'qwen/qwen3.8-27b': ('0.80', '4.00'),
}
KIT_SOURCE = 'td3/analysis/cost-method.md#1-prices-used-dated-and-sourced;https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/methode-cout-en.html'
FIELDS = ('configuration,panel,threshold,case_ids,nature,questions_submitted,correct,incorrect,'
          'abstentions,access_failures,attempts,known_usage_attempts,costed_attempts,input_tokens,'
          'output_tokens,elapsed_seconds,actual_spend_usd_ex_tax,actual_spend_evidence,'
          'api_equivalent_usd_ex_tax,known_subtotal_usd_ex_tax,api_equivalent_per_question_usd_ex_tax,'
          'price_date,price_source,trace_file,limitations,retries,deterministic_checks,'
          'usage_coverage,api_cost_coverage,missing_usage_attempts,integration_status').split(',')

def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

def number(value):
    if str(value).strip() in NA:
        return None
    result = Decimal(str(value))
    if not result.is_finite() or result < 0:
        raise ValueError(f'Expected a finite nonnegative number, got {value!r}')
    return result

def integer(value):
    result = number(value)
    if result is None:
        return None
    if result != result.to_integral_value():
        raise ValueError(f'Expected an integer counter, got {value!r}')
    return int(result)

def fmt(value):
    return 'N/A' if value is None else format(Decimal(value), 'f')

def attempt_key(row):
    return (row['provider'], row['model_requested'], row['case_id'], integer(row['attempts']))

def usage(row):
    # Groq's reasoning counter is already included in completion, not added again.
    return integer(row['tokens_prompt']), integer(row['tokens_completion'])

def refused(row):
    return row['http_status'] in {'401', '403', '404', '429'} and usage(row) == (None, None)

def cost(row, supplied):
    """Return API equivalent, real spend, date, source, real-spend evidence."""
    if refused(row):
        return Decimal(0), Decimal(0), '', '', 'HTTP ' + row['http_status'] + ': refusal before answer'
    native = number(row['cost_native'])
    api, date, source = None, '', ''
    proof = 'cost_native from raw trace' if native is not None else ''
    item = supplied.get(attempt_key(row))
    if item is not None:
        inp, out = usage(row)
        pi = number(item['input_price_usd_per_million'])
        po = number(item['output_price_usd_per_million'])
        stated = number(item['api_equivalent_usd_ex_tax'])
        date, source = item['price_date'].strip(), item['price_source'].strip()
        if pi is not None and po is not None and inp is not None and out is not None:
            if not date or not source:
                raise ValueError('A usable price needs its date and source')
            api = (inp * pi + out * po) / Decimal(1_000_000)
            expected_stated = api.quantize(Decimal(item['rounding_quantum'])) if item.get('rounding_quantum') else api
            if stated is None or abs(stated - expected_stated) > Decimal('0.000000000001'):
                raise ValueError(f'Per-call cost does not match tokens x prices: {attempt_key(row)}')
        elif stated is not None:
            raise ValueError(f'Cost supplied without exact-model prices/tokens: {attempt_key(row)}')
        real = number(item['actual_spend_usd_ex_tax'])
        evidence = item['actual_spend_evidence'].strip()
        if native is None and real is not None:
            if not evidence:
                raise ValueError('Missing native cost cannot become zero without plan evidence')
            native, proof = real, evidence
        elif real is not None and native != real:
            raise ValueError('Derived real spend conflicts with measured cost_native')
    return api, native, date, source, proof

def normalise_cost(item, traces_by_key):
    """Accept Marc's published historical schema without rewriting his CSV."""
    if 'api_equiv_usd_kit_prices_2026-10-05' not in item:
        return item
    key = attempt_key(item)
    original = traces_by_key.get(key)
    if original is None:
        raise ValueError(f'Cost refers to unknown attempt: {key}')
    for field in ('tokens_prompt', 'tokens_completion', 'http_status', 'date_utc', 'verdict'):
        if item[field].strip() != original[field].strip():
            raise ValueError(f'Marc source mismatch: {key}/{field}')
    pair = KIT_PRICES.get(item['model_requested'], ('', ''))
    stated = item['api_equiv_usd_kit_prices_2026-10-05']
    if refused(original) and number(stated) != 0:
        raise ValueError(f'Refusal must have documented zero API cost: {key}')
    return dict(item, input_price_usd_per_million=pair[0], output_price_usd_per_million=pair[1],
                api_equivalent_usd_ex_tax=stated, actual_spend_usd_ex_tax=item['real_spend_usd'],
                actual_spend_evidence=item['real_spend_basis'], price_date='2026-10-05' if pair[0] else '',
                price_source=KIT_SOURCE if pair[0] else '', rounding_quantum='0.0000001')

def audit_number(value):
    return integer(value.replace(' ', '').replace('\u00a0', '').replace('\u202f', ''))

def verify_audit(path, traces, models):
    audits = read(path)
    pretty = bool(audits and 'Model (model_requested)' in audits[0])
    data = [a for a in audits if a.get('Provider') != 'Total'] if pretty else audits
    model_field = 'Model (model_requested)' if pretty else 'model_requested'
    if {r[model_field] for r in data} != set(models) or len(data) != len(models):
        raise ValueError('Audit must have exactly one row per model')
    for audit in data:
        selected = [r for r in traces if r['model_requested'] == audit[model_field]]
        inp = sum(usage(r)[0] or 0 for r in selected)
        out = sum(usage(r)[1] or 0 for r in selected)
        controls = [('CSV Rows' if pretty else 'attempts', len(selected)),
                    ('tokens_prompt' if pretty else 'input_tokens', inp),
                    ('tokens_completion' if pretty else 'output_tokens', out)]
        if pretty:
            controls += [('Sum attempts',sum(integer(r['attempts']) for r in selected)),
                         ('HTTP 200 (known_usage)',sum(r['http_status']=='200' for r in selected)),
                         ('HTTP 429',sum(r['http_status']=='429' for r in selected))]
        for field, expected in controls:
            if audit_number(audit[field]) != expected:
                raise ValueError(f'Token audit mismatch: {audit[model_field]} / {field}')
    if pretty:
        totals = [a for a in audits if a['Provider']=='Total']
        if len(totals)!=1:
            raise ValueError('Expected exactly one Maya total row')
        for field in ('CSV Rows','Sum attempts','HTTP 200 (known_usage)','HTTP 429','tokens_prompt','tokens_completion'):
            if audit_number(totals[0][field]) != sum(audit_number(a[field]) for a in data):
                raise ValueError(f'Audit grand total mismatch: {field}')

def serialise(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()

def build(root=ROOT):
    folder = root / 'td3' / 'results'
    traces = read(root / 'td1/results/traces-td1.csv')
    details = read(folder / 'configuration-outcomes-by-question.csv')
    summaries = read(folder / 'configuration-outcomes.csv')
    refs = {r['case_id']: int(r['revenue_cents']) for r in read(root / 'td1/reference-td1.csv')}
    if len(refs) != 20:
        raise ValueError('Expected 20 independent references')
    calls = defaultdict(list)
    identities, model_providers = set(), {}
    for row in traces:
        key = attempt_key(row)
        if key in identities:
            raise ValueError(f'Duplicate HTTP attempt: {key}')
        identities.add(key)
        calls[(row['model_requested'], row['case_id'])].append(row)
        provider = model_providers.setdefault(row['model_requested'], row['provider'])
        if provider != row['provider']:
            raise ValueError('Model has multiple routes: detail must identify the provider')
        usage(row)
    for rows in calls.values():
        rows.sort(key=lambda r: (r['date_utc'], integer(r['attempts'])))
    supplied = {}
    traces_by_key = {attempt_key(r): r for r in traces}
    prices_path = folder / 'cost-per-call.csv'
    if prices_path.exists():
        for raw_item in read(prices_path):
            item = normalise_cost(raw_item, traces_by_key)
            key = attempt_key(item)
            if key not in identities or key in supplied:
                raise ValueError(f'Unknown or duplicated cost attempt: {key}')
            supplied[key] = item
        if set(supplied) != identities:
            raise ValueError('Per-call cost table must cover every raw attempt (N/A allowed)')
    audit_path = folder / 'token-audit.csv'
    if audit_path.exists():
        verify_audit(audit_path, traces, model_providers)
    grouped = defaultdict(list)
    for row in details:
        grouped[row['configuration']].append(row)
    if set(grouped) != {r['configuration'] for r in summaries} or len(summaries) != len(grouped):
        raise ValueError('Configuration summary/detail mismatch or duplicate summary')
    output = []
    for summary in summaries:
        conf = summary['configuration']
        rows = grouped[conf]
        if len(rows) != len(refs) or {r['case_id'] for r in rows} != set(refs):
            raise ValueError(f'Missing/duplicate questions in {conf}')
        selected, counters = [], Counter()
        for row in rows:
            models = [m.strip() for m in row['models_called'].split(';') if m.strip()]
            if len(set(models)) != len(models):
                raise ValueError('A model is called twice in one configuration/question')
            panel3 = {'openai/gpt-oss-120b', 'cohere/north-mini-code:free', 'qwen/qwen3.8-27b'}
            if conf.startswith('3-') and set(models) != panel3:
                raise ValueError('Fixed 2-of-3 panel was changed')
            if conf.startswith('4-') and set(models) != set(model_providers):
                raise ValueError('3-of-5 panel must include all five original models')
            if conf.startswith(('1-', '2-')) and len(models) != 1:
                raise ValueError('Single-model configuration calls multiple models')
            cell_rows = [attempt for m in models for attempt in calls[(m, row['case_id'])]]
            if len(cell_rows) != integer(row['model_calls']):
                raise ValueError(f'Retry/call count differs: {conf}/{row["case_id"]}')
            selected.extend(cell_rows)
            final = [calls[(m, row['case_id'])][-1] for m in models]
            values = [int(r['value']) for r in final if r['verdict'] in {'correct','incorrect'} and r['value'] != '']
            threshold = 2 if conf.startswith('3-') else 3 if conf.startswith('4-') else 2 if len(models) > 1 else 1
            votes = Counter(values)
            winner = next((v for v, n in votes.items() if n >= threshold), None)
            ref = refs[row['case_id']]
            expected = ('correct' if winner == ref else 'wrong') if winner is not None else ('no_answer' if len(models) == 1 else 'abstention')
            if 'deterministic reference' in row['note'] and expected != 'correct':
                expected, winner = 'abstention', None
            if row['outcome'] != expected or int(row['reference']) != ref:
                raise ValueError(f'Independent outcome mismatch: {conf}/{row["case_id"]}')
            if expected in {'correct','wrong'} and int(row['value_delivered']) != winner:
                raise ValueError('Delivered value differs from independently counted vote')
            if expected in {'abstention','no_answer'} and row['value_delivered'] != '':
                raise ValueError('An abstention cannot deliver a value')
            counters[expected] += 1
        base_calls = sum(len(r['models_called'].split(';')) for r in rows)
        used_models = {m.strip() for r in rows for m in r['models_called'].split(';')}
        if used_models != {m.strip() for m in summary['models'].split(';')}:
            raise ValueError('Summary model list differs from question-level plan')
        checks = sum('deterministic reference' in r['note'] for r in rows)
        derived = {'model_calls':len(selected), 'questions':len(rows), 'retries':len(selected)-base_calls,
                   'correct':counters['correct'], 'wrong_delivered':counters['wrong'],
                   'abstentions':counters['abstention'], 'no_answer':counters['no_answer'], 'deterministic_checks':checks}
        if any(integer(summary[k]) != v for k,v in derived.items()):
            raise ValueError(f'Summary totals differ from detail: {conf}')
        if Decimal(summary['calls_per_question']) != Decimal(len(selected))/len(rows):
            raise ValueError('Calls/question must divide by submitted questions')
        token_pairs = [usage(r) for r in selected]
        known = sum(a is not None and b is not None for a,b in token_pairs)
        costs = [cost(r, supplied) for r in selected]
        refusal_count = sum(refused(r) for r in selected)
        priced = sum(c[0] is not None and not refused(r) for r,c in zip(selected,costs))
        total = sum((c[0] for c in costs), Decimal(0)) if all(c[0] is not None for c in costs) else None
        real = sum((c[1] for c in costs), Decimal(0)) if all(c[1] is not None for c in costs) else None
        latency = [number(r['latency_ms']) for r in selected]
        elapsed = sum(latency, Decimal(0))/1000 if all(v is not None for v in latency) else None
        limits = ['PROVISIONAL: legacy TD1/TD2 batch; session-day model, updated prices and modified case not integrated',
                  'offline reconstruction, no new model calls; rows are alternative scenarios, do not add them',
                  'output includes reasoning once; elapsed_seconds sums attempt latency, not parallel wall time',
                  'historical actual spend is separate from API equivalent; deterministic/human labour excluded',
                  'choices assessed in-sample, not a general error rate']
        if known != len(selected):
            limits.append(f'{len(selected)-known} attempts lack usage; token columns are known subtotals')
        if not prices_path.exists():
            limits.append('Marc cost-per-call.csv pending: no historical price guessed')
        if not audit_path.exists():
            limits.append('Maya token-audit.csv pending: totals independently derived from raw traces')
        if prices_path.exists() and any('rounding_quantum' in c for c in supplied.values()):
            limits.append('Marc historical kit prices 2026-10-05 only; unverified December scenario excluded; per-call rounded CSV checked then totals summed at full precision')
        if audit_path.exists():
            limits.append('Maya audit reconciled; CSV Rows counts calls, Sum attempts sums retry indices and is not a call count')
        output.append(dict(configuration=conf,panel=summary['models'],threshold='2/3' if conf.startswith('3-') else '3/5' if conf.startswith('4-') else 'per-question policy' if conf.startswith('5-') else 'single',
            case_ids=';'.join(sorted(refs)),nature=';'.join(sorted({r['nature'] for r in selected})),
            questions_submitted=len(rows),correct=counters['correct'],incorrect=counters['wrong'],
            abstentions=counters['abstention']+counters['no_answer'],access_failures=refusal_count,attempts=len(selected),
            known_usage_attempts=known,costed_attempts=priced,input_tokens=sum(a or 0 for a,b in token_pairs),
            output_tokens=sum(b or 0 for a,b in token_pairs),elapsed_seconds=fmt(elapsed),actual_spend_usd_ex_tax=fmt(real),
            actual_spend_evidence='; '.join(sorted({c[4] for c in costs if c[4]})) + ('; incomplete evidence' if real is None else ''),
            api_equivalent_usd_ex_tax=fmt(total),known_subtotal_usd_ex_tax=fmt(sum((c[0] for c in costs if c[0] is not None),Decimal(0))) if total is None else '',
            api_equivalent_per_question_usd_ex_tax=fmt(total/len(rows)) if total is not None else 'N/A',
            price_date=';'.join(sorted({c[2] for c in costs if c[2]})) or 'N/A',price_source=';'.join(sorted({c[3] for c in costs if c[3]})) or 'N/A',
            trace_file='td1/results/traces-td1.csv;td3/results/configuration-outcomes-by-question.csv',limitations=' | '.join(limits),
            retries=derived['retries'],deterministic_checks=checks,usage_coverage=f'{known}/{len(selected)}',
            api_cost_coverage=f'{priced}/{known}',missing_usage_attempts=len(selected)-known,integration_status='provisional_legacy_only'))
    return output

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Regenerate only configuration-comparison.csv')
    parser.add_argument('--require-complete', action='store_true', help='Fail if this is not a complete official TD3 submission')
    args = parser.parse_args()
    try:
        output = build()
        path = TD3 / 'configuration-comparison.csv'
        content = serialise(output)
        if args.write:
            path.write_text(content, encoding='utf-8')
            print('WRITTEN td3/results/configuration-comparison.csv (provisional)')
        elif not path.exists() or path.read_text(encoding='utf-8-sig') != content:
            raise ValueError('Comparison missing or stale; use --write after reviewing input changes')
        print(f'PASS: {len(output)} legacy scenario rows; counts, retries, outcomes and tokens reconciled.')
        print('NOTE: historical table only (kit prices 2026-10-05). The table of the day and the modified case are rebuilt by: python3 td3/scripts/build_td3_replay.py')
        if args.require_complete:
            print('INCOMPLETE: this check does not certify the official TD3 hand-in.', file=sys.stderr)
            return 2
        return 0
    except (ValueError, KeyError, InvalidOperation, OSError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
