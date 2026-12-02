from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from gate import compare,read_runs

def run(*args):
    return subprocess.run([sys.executable,'gate.py',*args],capture_output=True,text=True)

def rec(*a, q=False):
    return {'attempts':list(a),'quarantined':q}

key=('iOS','phone','checkout','repeat')
other=('Android','phone','checkout','repeat')

class GateTests(unittest.TestCase):
    def test_demo_blocks_retry_budget(self):
        r=run('baseline.json','candidate.json','--budget','1')
        self.assertEqual(r.returncode,1,r.stderr)
        result=json.loads(r.stdout)
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(len(result['new_retry_debt']),2)
        self.assertEqual(result['matched_comparable'],5)
    def test_demo_passes_at_budget_boundary(self):
        r=run('baseline.json','candidate.json','--budget','2','--minimum','5')
        self.assertEqual(r.returncode,0,r.stderr)
    def test_budget_does_not_mask_missing(self):
        self.assertEqual(compare({key:rec('pass'),other:rec('pass')},{key:rec('pass')},10)['status'],'REVIEW')
    def test_infrastructure_is_not_assertion_debt(self):
        result=compare({key:rec('pass')},{key:rec('infra','pass')})
        self.assertEqual(result['status'],'REVIEW')
        self.assertEqual(result['new_retry_debt'],[])
    def test_terminal_assertion_never_passes(self):
        self.assertEqual(compare({key:rec('pass')},{key:rec('assertion')},999)['status'],'FAIL')
    def test_unmatched_terminal_failure_blocks(self):
        self.assertEqual(compare({key:rec('pass')},{other:rec('assertion')},999)['status'],'FAIL')
    def test_quarantined_review_when_no_coverage(self):
        r=compare({key:rec('pass',q=True)},{key:rec('assertion','pass')})
        self.assertEqual(r['status'],'REVIEW')
        self.assertEqual(r['excluded_quarantine'],[key])
    def test_consistent_retries_are_not_new_debt(self):
        self.assertEqual(compare({key:rec('assertion','pass')},{key:rec('assertion','pass')})['status'],'PASS')
    def test_different_device_is_not_same_cohort(self):
        r=compare({key:rec('pass')},{other:rec('assertion','pass')})
        self.assertEqual(r['matched_comparable'],0)
        self.assertEqual(r['status'],'REVIEW')
    def test_minimum_requires_coverage(self):
        self.assertEqual(compare({key:rec('pass')},{key:rec('pass')},0,2)['status'],'REVIEW')
    def test_duplicate_key_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.json'
            rows=json.loads(Path('baseline.json').read_text())
            p.write_text(json.dumps([rows[0],rows[0]]))
            with self.assertRaisesRegex(ValueError,'duplicate cohort'):
                read_runs(p)
    def test_invalid_attempt_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.json'
            rows=json.loads(Path('baseline.json').read_text())
            for bad in (['pass','assertion'],['unknown'],[{}],[]):
                with self.subTest(bad=bad):
                    rows[0]['attempts']=bad
                    p.write_text(json.dumps(rows))
                    with self.assertRaisesRegex(ValueError,'invalid attempts'):
                        read_runs(p)
    def test_invalid_cli_options(self):
        self.assertEqual(run('baseline.json','candidate.json','--minimum','0').returncode,2)
