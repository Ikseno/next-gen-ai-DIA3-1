"""Regression tests for the integration: python -m unittest discover -s td3/scripts -p test_check_td3.py."""
import copy
import csv
import importlib.util
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('integration', Path(__file__).with_name('check_td3.py'))
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)

class ReconciliationTests(unittest.TestCase):
    def row(self):
        return dict(provider='groq', model_requested='example', case_id='C01', attempts='1',
                    tokens_prompt='4000', tokens_completion='1000', tokens_reasoning='800',
                    http_status='200', cost_native='')

    def test_missing_is_not_zero(self):
        self.assertIsNone(M.number(''))
        self.assertEqual(M.number('0'), Decimal(0))
        self.assertIsNone(M.cost(self.row(), {})[0])
        self.assertIsNone(M.cost(self.row(), {})[1])

    def test_one_call_and_no_double_reasoning(self):
        row = self.row()
        item = dict(input_price_usd_per_million='10', output_price_usd_per_million='50',
                    api_equivalent_usd_ex_tax='0.09', actual_spend_usd_ex_tax='0',
                    actual_spend_evidence='test-only documented free plan', price_date='2026-12-11',
                    price_source='https://example.test/fixture')
        result = M.cost(row, {M.attempt_key(row):item})
        self.assertEqual(result[0], Decimal('0.09'))
        self.assertEqual(M.usage(row), (4000,1000))
        item['api_equivalent_usd_ex_tax'] = '0.13'
        with self.assertRaises(ValueError):
            M.cost(row, {M.attempt_key(row):item})

    def test_refusal_and_unknown_network_cost(self):
        row = self.row(); row.update(http_status='429',tokens_prompt='',tokens_completion='')
        self.assertEqual(M.cost(row,{})[:2], (Decimal(0),Decimal(0)))
        row['http_status']=''
        self.assertEqual(M.cost(row,{})[:2], (None,None))

    def test_no_unsupported_derived_zero(self):
        row=self.row()
        item=dict(input_price_usd_per_million='',output_price_usd_per_million='',
                  api_equivalent_usd_ex_tax='',actual_spend_usd_ex_tax='0',actual_spend_evidence='',
                  price_date='',price_source='')
        with self.assertRaises(ValueError):
            M.cost(row,{M.attempt_key(row):item})

    def test_source_controls_and_tampered_retry(self):
        baseline=M.build()
        controls={r['configuration']:(r['attempts'],r['retries'],r['correct'],r['incorrect'],r['abstentions']) for r in baseline}
        self.assertEqual(controls['3-quorum-2-of-3'],(65,5,16,1,3))
        self.assertEqual(controls['4-quorum-3-of-5'],(106,6,17,0,3))
        by_name={r['configuration']:r for r in baseline}
        self.assertEqual(Decimal(by_name['2-best-single-gpt-oss-120b']['api_equivalent_usd_ex_tax']),Decimal('0.0050271'))
        self.assertEqual(by_name['3-quorum-2-of-3']['api_equivalent_usd_ex_tax'],'N/A')
        self.assertEqual(by_name['3-quorum-2-of-3']['api_cost_coverage'],'40/60')
        self.assertTrue(all(r['actual_spend_usd_ex_tax']=='N/A' for r in baseline))
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            files=['td1/results/traces-td1.csv','td1/reference-td1.csv',
                   'td3/results/configuration-outcomes.csv','td3/results/configuration-outcomes-by-question.csv']
            for name in files:
                path=root/name; path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes((M.ROOT/name).read_bytes())
            path=root/'td3/results/configuration-outcomes-by-question.csv'
            rows=M.read(path); rows[0]['model_calls']='99'
            with path.open('w',encoding='utf-8',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=rows[0]); writer.writeheader();writer.writerows(rows)
            with self.assertRaisesRegex(ValueError,'Retry/call'):
                M.build(root)

    def test_published_marc_rounding_preserves_exact_total(self):
        row=self.row()
        row.update(model_requested='openai/gpt-oss-20b',tokens_prompt='1',tokens_completion='1',
                   date_utc='2026-10-21 12:00:00',verdict='correct')
        raw=dict(row,real_spend_usd='N/A',real_spend_basis='plan not evidenced')
        raw['api_equiv_usd_kit_prices_2026-10-05']='0.0000004'
        item=M.normalise_cost(raw,{M.attempt_key(row):row})
        self.assertEqual(M.cost(row,{M.attempt_key(row):item})[0],Decimal('0.000000375'))
        raw['tokens_completion']='2'
        with self.assertRaisesRegex(ValueError,'source mismatch'):
            M.normalise_cost(raw,{M.attempt_key(row):row})

    def test_maya_audit_detects_wrong_attempt_total(self):
        traces=M.read(M.ROOT/'td1/results/traces-td1.csv')
        audits=M.read(M.TD3/'token-audit.csv')
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'audit.csv'
            audits[-1]['CSV Rows']='112'
            with path.open('w',encoding='utf-8',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=audits[0]);writer.writeheader();writer.writerows(audits)
            with self.assertRaisesRegex(ValueError,'grand total mismatch'):
                M.verify_audit(path,traces,{r['model_requested'] for r in traces})

if __name__ == '__main__':
    unittest.main()
