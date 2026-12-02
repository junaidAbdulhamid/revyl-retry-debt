"""Report new retry debt in matched before/after test cohorts."""
import argparse
import json
from pathlib import Path

STATUSES = {'pass','assertion','infra'}

def paths_unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f'duplicate JSON key: {key}')
        obj[key] = value
    return obj

def read_runs(path):
    rows = json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=paths_unique)
    if not isinstance(rows, list) or not rows:
        raise ValueError('expected a nonempty array')
    runs = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'platform','device','test','sample','attempts','quarantined'}:
            raise ValueError('invalid row fields')
        key = tuple(row[field] for field in ('platform','device','test','sample'))
        if any(not isinstance(x, str) or not x or x != x.strip() for x in key):
            raise ValueError('matching keys must be nonempty trimmed strings')
        if key in runs:
            raise ValueError('duplicate cohort key: ' + ' / '.join(key))
        seq = row['attempts']
        if (type(row['quarantined']) is not bool or not isinstance(seq, list) or not seq or
            any(not isinstance(x, str) or x not in STATUSES for x in seq) or 'pass' in seq[:-1]):
            raise ValueError('invalid attempts/quarantine for ' + ' / '.join(key))
        runs[key] = row
    return runs

def kind(row):
    steps = row['attempts']
    if 'infra' in steps:
        return 'infra'
    if steps[-1] != 'pass':
        return 'terminal_failure'
    return 'recovered' if steps[0] == 'assertion' else 'clean'

def compare(before, after, budget=0, minimum=1):
    clean, debt, baseline_retry, remaining_retry, removed, added, quarantined, infra, failures = ([] for _ in range(9))
    for k in sorted(before.keys() | after.keys()):
        a,b = before.get(k),after.get(k)
        if (a and a['quarantined']) or (b and b['quarantined']):
            quarantined.append(k)
        elif b is None:
            removed.append(k)
        elif a is None:
            added.append(k)
            if kind(b) == 'terminal_failure':
                failures.append(k)
            elif kind(b) == 'infra':
                infra.append(k)
        elif kind(b) == 'terminal_failure':
            failures.append(k)
        elif kind(a) not in {'recovered', 'clean'} or kind(b) == 'infra':
            infra.append(k)
        elif kind(b) == 'recovered':
            (remaining_retry if kind(a) == 'recovered' else debt).append(k)
        else:
            (baseline_retry if kind(a) == 'recovered' else clean).append(k)
    count = len(clean)+len(debt)+len(baseline_retry)+len(remaining_retry)
    status = ('FAIL' if failures or len(debt)>budget else
              'REVIEW' if removed or added or infra or count<minimum else 'PASS')
    return dict(status=status, matched_comparable=count, budget=budget, minimum=minimum,
                new_retry_debt=debt, recovered_in_both=remaining_retry, improved=baseline_retry,
                unchanged_clean=clean, missing_candidate=removed, new_candidate=added,
                excluded_quarantine=quarantined, not_comparable=infra, candidate_terminal_failures=failures)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline'); parser.add_argument('candidate')
    parser.add_argument('--budget',type=int,default=0)
    parser.add_argument('--minimum',type=int,default=1)
    args=parser.parse_args()
    if args.budget < 0 or args.minimum < 1:
        parser.error('budget must be nonnegative and minimum must be positive')
    try:
        r=compare(read_runs(args.baseline),read_runs(args.candidate),args.budget,args.minimum)
    except (ValueError,OSError) as e:
        parser.error(str(e))
    print(json.dumps(r,indent=2))
    return int(r['status'] != 'PASS')

if __name__=='__main__':
    raise SystemExit(main())
