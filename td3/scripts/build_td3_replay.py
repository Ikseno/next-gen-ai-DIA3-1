#!/usr/bin/env python3
"""DIA3-1 TD3 — reproducible offline replay from our TD1 traces and official-day data.
Rebuilds current and 120B-withdrawn (HTTP 404) configuration tables, plus per-case evidence.
The original day CSV is also supported when present; its reduced projection is bundled here.
"""
from __future__ import annotations
import csv
from decimal import Decimal
from collections import defaultdict, Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent.parent/'results'
ROOT=HERE.parents[1]
SRC=ROOT/'td1/results/traces-td1.csv'
DAY=HERE.parent/'data'/'traces-day-model-compact.csv'
PRICES=HERE.parent/'data'/'day-prices.csv'
M120='openai/gpt-oss-120b'
M20='openai/gpt-oss-20b'
Q='qwen/qwen3.8-27b'
N='cohere/north-mini-code:free'
D='dots-studio/dots-3-note-preview:free'
LING='inclusionai/ling-3.0-flash-sante:free'
MODELS=[M120,M20,Q,N,D,LING]
PERIOD={'C01','C04','C05','C06','C07','C20'}
PRODUCT={'C03','C12','C13','C14'}
ORDER_AGE={'C10','C18'}
AGE={'C02','C08','C09','C11','C15','C16','C17','C19'}
ALL_IDS=[f'C{i:02d}' for i in range(1,21)]


def load_csv(path):
    with open(path,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))


def integer(s):
    try:
        if isinstance(s,bool): return None
        if str(s).strip().startswith('+'): return None
        v=int(str(s));return v
    except (ValueError,TypeError):return None


def load_sources():
    td1=load_csv(SRC); day=load_csv(DAY); price=load_csv(PRICES)
    groups=defaultdict(list)
    for r in td1:
        groups[(r['model_requested'],r['case_id'])].append(r)
    for r in day:
        z=dict(r,model_requested=LING,provider='openrouter')
        groups[(LING,r['case_id'])].append(z)
    for key,v in groups.items():
        v.sort(key=lambda t:int(t.get('attempts') or 1))
    for m in MODELS:
        for c in ALL_IDS: assert (m,c) in groups,(m,c)
    refs={}
    for c in ALL_IDS:
        vals={int(groups[m,c][-1]['reference']) for m in MODELS}
        assert len(vals)==1,(c,vals)
        refs[c]=vals.pop()
    rates={x['model_id']:(Decimal(x['input_usd_per_million']),Decimal(x['output_usd_per_million']))
           for x in price if x.get('input_usd_per_million') not in ('','N/A')}
    assert len(td1)==106 and len(day)==20
    return groups,refs,rates


def vote(c,panel,groups,withdrawn):
    assert len(panel)==len(set(panel))
    valid=[]
    for m in panel:
        if withdrawn and m==M120:continue
        r=groups[m,c][-1]
        if r['http_status']=='200' and integer(r['value']) is not None:
            valid.append((m,int(r['value'])))
    cnt=Counter(v for m,v in valid)
    k=2 if len(panel)==3 else 3
    good=[(v,n) for v,n in cnt.items() if n>=k]
    if good:
        assert len(good)==1
        return good[0][0], 'consensus', good[0][1]
    return None,'abstention',max(cnt.values(),default=0)


def request_models(c,conf,withdrawn,groups):
    """List of attempted models, result, why. Quorum n stays unchanged if 120B is withdrawn."""
    if conf=='1_20b_seul':return [M20], int(groups[M20,c][-1]['value']), 'single'
    if conf=='2_120b_seul':return [M120], None if withdrawn else int(groups[M120,c][-1]['value']), 'retired' if withdrawn else 'single'
    if conf=='3_modele_du_jour':return [LING],int(groups[LING,c][-1]['value']),'day replay'
    if conf=='4_quorum_TD2_2_sur_3':
        panel=[M120,N,Q];v,why,k=vote(c,panel,groups,withdrawn);return panel,v,f'{why} ({k} votes)'
    if conf=='5_quorum_jour_2_sur_3':
        panel=[M120,M20,LING];v,why,k=vote(c,panel,groups,withdrawn);return panel,v,f'{why} ({k} votes)'
    if conf=='6_routage_client':
        if c in PERIOD|PRODUCT:
            panel=[D,N,Q]  # 3 cheapest eligible among four independent families
            v,why,k=vote(c,panel,groups,withdrawn)
            return panel,v,f'pairC-v2.2 / F1-F3 customer / {why} ({k} votes)'
        if c in ORDER_AGE:
            x=int(groups[M20,c][-1]['value']);return [M20],x if x==int(groups[M20,c][-1]['reference']) else None,'F2b: 20B + independent SQL check'
        assert c in AGE
        if withdrawn:
            # Rule v2.2: no other TD1 level-3 model. No paid route remains for 120B.
            # Validated SQL / human handover is OUTSIDE its model-call simulation.
            return [M120],None,'F2: HTTP 404; no level-3 model fallback; abstain / handover outside simulator'
        x=int(groups[M120,c][-1]['value'])
        return [M120],x if x==int(groups[M120,c][-1]['reference']) else None,'F2: 120B + independent SQL check'
    if conf=='7_quorum_3_sur_5_facultatif':
        panel=[M120,M20,N,Q,D];v,why,k=vote(c,panel,groups,withdrawn);return panel,v,f'{why} ({k} votes)'
    if conf=='8_routage_dashboard_facultatif':
        model=D if c in PERIOD|PRODUCT else M20 if c in ORDER_AGE else M120
        if withdrawn and model==M120:return [M120],None,'F2: 120B unavailable / no level-3 fallback'
        x=int(groups[model,c][-1]['value'])
        if c in ORDER_AGE and x!=int(groups[model,c][-1]['reference']):return [model],None,'F2b deterministic check failed'
        return [model],x,'dashboard: format / age reference'
    raise ValueError(conf)


def case_line(c,conf,withdrawn,groups,refs,rates):
    models,value,reason=request_models(c,conf,withdrawn,groups)
    attempts=[]
    for m in models:
        if withdrawn and m==M120:
            attempts.append(dict(model=m,case=c,status='404',input=None,output=None,spend=Decimal('0'),cost=Decimal('0'),price_known=True,real_known=True,synthetic=True))
            continue
        for r in groups[m,c]:
            http=r.get('http_status',''); inp=integer(r.get('tokens_prompt',''));out=integer(r.get('tokens_completion',''))
            if http!='200':
                assert http=='429',(m,c,http)
                attempts.append(dict(model=m,case=c,status=http,input=None,output=None,spend=Decimal('0'),cost=Decimal('0'),price_known=True,real_known=True,synthetic=False))
            else:
                rate=rates.get(m)
                cost=((Decimal(inp)*rate[0]+Decimal(out)*rate[1])/Decimal(1_000_000)) if rate and inp is not None and out is not None else None
                spend=Decimal(r['cost_native']) if r.get('cost_native','') not in ('','N/A') else None
                attempts.append(dict(model=m,case=c,status=http,input=inp,output=out,spend=spend,cost=cost,price_known=cost is not None,real_known=spend is not None,synthetic=False))
    ans='no_answer' if value is None else ('correct' if value==refs[c] else 'wrong')
    assert ans in ('correct','wrong','no_answer')
    return {'configuration':conf,'case_id':c,'models_attempted':'; '.join(models),'answer':value if value is not None else '',
            'reference':refs[c],'outcome':ans,'explanation':reason,'attempts':len(attempts),
            'access_failures':sum(x['status']!='200' for x in attempts),
            'http_404':sum(x['status']=='404' for x in attempts),
            'http_429':sum(x['status']=='429' for x in attempts),
            'known_usage_attempts':sum(x['input'] is not None and x['output'] is not None for x in attempts),
            'costed_attempts':sum(x['cost'] is not None and x['status']=='200' for x in attempts),
            'input_tokens':sum(x['input'] or 0 for x in attempts),
            'output_tokens':sum(x['output'] or 0 for x in attempts),
            'api_complete':all(x['price_known'] for x in attempts),
            'api_subtotal_usd':sum((x['cost'] or Decimal('0')) for x in attempts),
            'real_complete':all(x['real_known'] for x in attempts),
            'real_subtotal_usd':sum((x['spend'] or Decimal('0')) for x in attempts),
            'synthetic_404':sum(x['synthetic'] for x in attempts),
            'nature':'simulation_modified_case' if withdrawn else 'replay_original_traces'}


def write_csv(path,rows,keys):
    with path.open('w',encoding='utf-8',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=keys);wr.writeheader()
        for row in rows:
            wr.writerow({k:str(row[k]) if isinstance(row[k],Decimal) else row[k] for k in keys})


def build(withdrawn=False):
    groups,refs,rates=load_sources()
    names=['1_20b_seul','2_120b_seul','3_modele_du_jour','4_quorum_TD2_2_sur_3','5_quorum_jour_2_sur_3','6_routage_client',
           '7_quorum_3_sur_5_facultatif','8_routage_dashboard_facultatif']
    cases=[case_line(c,n,withdrawn,groups,refs,rates) for n in names for c in ALL_IDS]
    detail_name='modified-case-by-question.csv' if withdrawn else 'configuration-by-question-jour.csv'
    summary_name='modified-case-comparison.csv' if withdrawn else 'configuration-comparison-jour.csv'
    write_csv(HERE/detail_name,cases,['configuration','case_id','models_attempted','answer','reference','outcome','explanation','attempts','access_failures','http_404','http_429','known_usage_attempts','costed_attempts','input_tokens','output_tokens','api_complete','api_subtotal_usd','real_complete','real_subtotal_usd','synthetic_404','nature'])
    summary=[]
    for n in names:
        z=[x for x in cases if x['configuration']==n]
        assert len(z)==20
        answers=Counter(x['outcome'] for x in z)
        if n=='4_quorum_TD2_2_sur_3' and not withdrawn:assert [answers['correct'],answers['wrong'],answers['no_answer']]==[16,1,3]
        if n=='7_quorum_3_sur_5_facultatif' and not withdrawn:assert [answers['correct'],answers['wrong'],answers['no_answer']]==[17,0,3]
        if n=='6_routage_client' and not withdrawn:assert [answers['correct'],answers['wrong'],answers['no_answer']]==[20,0,0]
        s={k:sum(x[k] for x in z) for k in ['attempts','access_failures','http_404','http_429','known_usage_attempts','costed_attempts','input_tokens','output_tokens','api_subtotal_usd','real_subtotal_usd','synthetic_404']}
        complete=all(x['api_complete'] for x in z)
        realcomplete=all(x['real_complete'] for x in z)
        penalty=Decimal(answers['wrong'])*Decimal('200')/Decimal('20')+Decimal(answers['no_answer'])*Decimal('2')/Decimal('20')
        totalcost=s['api_subtotal_usd']/Decimal(20)+penalty if complete else None
        row={'configuration':n,'questions':20,'correct':answers['correct'],'wrong':answers['wrong'],'no_answer':answers['no_answer'],
             'attempts':s['attempts'],'access_failures':s['access_failures'],'http_404':s['http_404'],'http_429':s['http_429'],
             'known_usage_attempts':s['known_usage_attempts'],'costed_attempts':s['costed_attempts'],
             'input_tokens':s['input_tokens'],'output_tokens':s['output_tokens'],
             'api_equivalent_usd':'%.9f'%s['api_subtotal_usd'] if complete else 'N/A',
             'known_api_subtotal_usd':'%.9f'%s['api_subtotal_usd'],
             'api_coverage':f"{s['costed_attempts']}/{s['known_usage_attempts']}",
             'api_per_question_usd':'%.9f'%(s['api_subtotal_usd']/Decimal(20)) if complete else 'N/A',
             'real_spend_usd':'%.9f'%s['real_subtotal_usd'] if realcomplete else 'N/A',
             'real_known_subtotal_usd':'%.9f'%s['real_subtotal_usd'],
             'error_penalty_per_question_usd':'%.9f'%penalty,
             'total_model_plus_risk_per_question_usd':'%.9f'%totalcost if totalcost is not None else 'N/A',
             'known_lower_bound_plus_risk_per_question_usd':'%.9f'%(s['api_subtotal_usd']/Decimal(20)+penalty),
             'source_date':'2026-12-02 (paid prices); 2026-12-11 (assignment)',
             'scenario':'120B removed, synthetic HTTP 404' if withdrawn else 'historical TD1 + provided day-model replay'}
        assert row['correct']+row['wrong']+row['no_answer']==20
        summary.append(row)
    keys=list(summary[0]);write_csv(HERE/summary_name,summary,keys)
    return summary

if __name__=='__main__':
    a=build(False);b=build(True)
    print('CONFIGURATION | initial [right/wrong/no answer] → retired 120B [right/wrong/no answer] | attempts | 404 | API full/partial')
    for x,y in zip(a,b):
        assert x['configuration']==y['configuration']
        print(f"{x['configuration']:<34} | {x['correct']:2}/{x['wrong']}/{x['no_answer']} -> {y['correct']:2}/{y['wrong']}/{y['no_answer']} | {x['attempts']:3}->{y['attempts']:3} | {y['http_404']:2} | {x['api_equivalent_usd']}/{y['api_equivalent_usd']}")
