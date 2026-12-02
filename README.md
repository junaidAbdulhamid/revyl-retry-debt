# Retry Debt Gate

An independent, offline release check inspired by [Revyl](https://revyl.com/), which already ships [workflow stability tracking and quarantine](https://docs.revyl.com/tests/workflows) and [test retries](https://docs.revyl.com/tests/run). This prototype is a separate, matched before/after budget over normalized attempt logs. It does not claim Revyl lacks a similar internal signal. No Revyl API, SDK, devices or real customer data were used.

## Run it

Python 3.10+, standard library only:

```sh
python -m unittest -v
python gate.py baseline.json candidate.json --budget 1 --minimum 5
```

The synthetic comparison intentionally exits 1: all five matching runs eventually passed, but checkout newly needed assertion retries on both iOS and Android. Two newly retry-dependent runs exceed the absolute budget of one. Raising the budget to two passes this fixture. The expected JSON is checked in as `demo-result.json`.

## Input and decisions

Each JSON array item has exactly `platform`, `device`, `test`, `sample`, `attempts`, and boolean `quarantined`. The first four nonempty strings form a unique key. A sample is a stable fixture and repeat ID; choose it before comparing releases. Attempt labels are `pass`, `assertion`, and `infra`; a pass ends the sequence. The records must use the same attempt-label semantics and retry policies on both releases.

- **New debt:** baseline passed on the first attempt; candidate passed after one or more assertion failures. Improvement elsewhere does not cancel it.
- **FAIL:** the count of newly recovered runs exceeds the budget, or a non-quarantined candidate has a terminal assertion failure.
- **REVIEW:** unmatched cohorts, too few comparable runs, unreliable baseline evidence, or infrastructure interference. Mixed assertion/infrastructure sequences are not classified as product failures.
- **PASS:** no outstanding coverage/infrastructure issue, adequate matches and no budget violation.

Any case quarantined on either release is reported but omitted from comparisons. Pass exits 0, fail/review exits 1, and malformed inputs or flags exit 2. Counts are about these matched runs, not a statistical flake-rate estimate. This is a normalization target, not a drop-in adapter for Revyl's native exports.

## Why this startup?

Revyl's [engineering internship](https://www.ycombinator.com/companies/revyl/jobs/SduBVhc-engineering-intern) lists any school year, San Francisco, and U.S. citizenship/visa only. It calls out reliability and internal tooling. The posting does not specify a summer term.
