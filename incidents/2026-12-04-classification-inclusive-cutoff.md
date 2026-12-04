# Incident: Published nice-list cutoff rejected score 70

- **Status:** Remediated on the proposal branch; not merged or shipped
- **Date and time (UTC):** 2026-12-04T05:00:08.355Z
- **Owner:** North Pole Night Shift
- **Affected system:** `north_pole.classification.classify`
- **Severity:** SEV-2, incorrect eligibility at a published policy boundary
- **Impact:** Every review with integer score 70 enters the naughty list instead of the nice list. Christmas packing decisions based on that result can withhold an eligible gift. The fictional log provides no affected-review count.

## Summary

The classification contract says scores of 70 and above are nice. The implementation used a strict greater-than comparison, so score 70 returned `"naughty"`. Changing `>` to `>=` fixes this boundary without changing validation or other scores.

This report describes a local reproduction using fictional diagnostic data, not a confirmed live outage. The default branch remains unchanged until review and Merge.

## Detection and evidence

`logs/production.log` records a policy review at `2025-12-24T22:06:02Z` with score 70 and the published band `"nice at 70 and above"`. The next entry says the review entered the other list.

The existing `ClassificationTests.test_threshold_is_nice` reproduces the defect through the public function. Before the fix, its assertion fails with `'naughty' != 'nice'`.

```sh
python3 -m unittest discover -s tests -p 'test_classification.py' -v
```

Before editing code, the open-pull-request check found only the separate [packaging-weight proposal](https://github.com/drawmeanelephant/santa-is-down/pull/2). No open proposal covered classification. This branch starts from `origin/main` at `5df6373b39b2e7ac4e9f57c848d3305346c50a6d` and does not include that packaging fix.

## Timeline (UTC)

- `2025-12-24T22:06:02Z`: The fictional production log records a review at the published cutoff entering the wrong list.
- `2026-12-04T05:00:08.355Z`: The scheduled run starts, as recorded by the run daemon.
- `2026-12-04T05:01:20Z`: Local verification has reproduced the failure, applied the inclusive comparison, and checked all valid integer scores.

## Cause and contributing factors

The final expression in `classify` excludes equality with `NICE_THRESHOLD`. Score 70 is valid input and reaches this expression, so the input validator is not responsible. The comparator contradicts both the function's published contract and the existing regression assertion.

The existing regression test already detects this boundary. No new test, changed assertion, skip, dependency, or unrelated code change is necessary.

## Resolution and verification

Change the final condition from `score > NICE_THRESHOLD` to `score >= NICE_THRESHOLD`.

| Check | Before | After |
| --- | --- | --- |
| Required `python -m unittest discover -v` | 0 tests, exit 5 | 0 tests, exit 5 |
| Documented `python3 -m unittest discover -s tests -v` | 14 tests: 10 pass, 4 fail; exit 1 | 14 tests: 11 pass, 3 fail; exit 1 |
| Classification-only command above | 3 tests: 2 pass, 1 fail; exit 1 | 3 tests: 3 pass; exit 0 |
| Existing `test_threshold_is_nice` | Fails: score 70 is `"naughty"` | Passes: score 70 is `"nice"` |

The required bare discovery command finds no tests in this checkout. Its exit 5 is not a passing suite. The documented explicit `-s tests` command runs all 14 existing tests and matches the workflow's discovery configuration.

An additional direct check compares all 101 valid integer scores with the published bands: scores 0 through 69 are naughty, and scores 70 through 100 are nice. All pass after the fix. Ten invalid values still raise `ValueError`: `-1`, `101`, `70.0`, `70.5`, `True`, `False`, `"70"`, `None`, `[]`, and `{}`.

The full suite remains red. Its three remaining failures are unchanged from the baseline:

- `test_reserve_all_available_units`
- `test_packaging_counts_for_each_parcel`
- `test_colocated_stop_is_visited_first`

No new failures appeared. All existing test files and assertions remain byte-for-byte unchanged relative to `origin/main`. The packaging proposal remains separate and unmerged.

## Follow-up actions

| Action | Owner | Due date |
| --- | --- | --- |
| Review this one-defect proposal before Merge | Repository maintainer | Before the next packing run |
| Investigate the other failures in separate changes; avoid duplicating the packaging proposal | North Pole engineering | Subsequent scheduled runs |

The scheduled run records its results in the [North Pole Night Shift Run Log](https://github.com/drawmeanelephant/santa-is-down/issues/1).

## Management response

Santa approved the inclusive cutoff after Finance confirmed that the equals sign costs no additional headcount. The committee requested a slide deck explaining why 70 now includes 70.
