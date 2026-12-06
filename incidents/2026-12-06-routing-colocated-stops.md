# Incident: Zero-distance deliveries bypassed by route planning

- **Status:** Remediated on branch, pending review and merge
- **Severity:** SEV-2, simulated dispatch planning degradation
- **Date and time (UTC):** 2026-12-06T13:54:27Z
- **Owner:** North Pole Night Shift
- **Affected system:** `north_pole.routing.plan_route`
- **Impact:** Colocated deliveries lose nearest-stop priority. A route whose remaining stops are all colocated raises `ValueError` and cannot complete planning.

## Summary

The route planner discarded zero-distance candidates before selecting the nearest
stop. Zero is a valid distance under the public contract. Removing the filter
restores nearest-neighbor selection and the existing alphabetical tie-breaker.

This report concerns the repository's fictional Christmas operation. No live
outage, delayed-delivery count, or financial loss was measured.

## Detection and evidence

`logs/production.log` records a shared loading dock being bypassed at
`2025-12-24T22:01:14Z`. The existing
`RoutingTests.test_colocated_stop_is_visited_first` reproduces the defect.
For distances from Depot to A of zero and Depot to B of three, the old planner
returns `["Depot", "B", "A"]` instead of `["Depot", "A", "B"]`.

A direct call with only A remaining and `{("Depot", "A"): 0}` raises
`ValueError: min() iterable argument is empty` before the fix. After the fix,
the same call returns `["Depot", "A"]`.

Open pull requests were checked before implementation. The
[classification fix](https://github.com/drawmeanelephant/santa-is-down/pull/3)
and [payload fix](https://github.com/drawmeanelephant/santa-is-down/pull/2)
do not overlap this routing change.

## Timeline (UTC)

- 2026-12-06T13:54:27Z: Baseline evidence recorded and unrelated local inventory edit identified.
- 2026-12-06T13:55:49Z: Routing remediation and before-and-after checks verified.

## Cause and contributing factors

`min((distance, stop) for distance, stop in candidates if distance)` tests
distance truthiness. Python treats zero as false, so the planner removes valid
nearest stops. If every candidate has distance zero, `min()` receives no values.
The first wrong decision is this filter, not missing input validation.

The tuple ordering already implements distance priority and alphabetical ties.
Calling `min(candidates)` preserves both rules without adding state or guards.

## Resolution and verification

Only the candidate selection in `north_pole/routing.py` changed.
All existing tests and assertions remain unchanged.

| Check | Before | After |
| --- | --- | --- |
| `python -m unittest discover -v` from repository root | 0 tests, exit 5 | 0 tests, exit 5 |
| `python3 -m unittest discover -s tests -v`, existing working tree | 14 tests, 11 pass, 3 fail | 14 tests, 12 pass, 2 fail |
| `python3 -m unittest discover -s tests -p test_routing.py -v` | 4 tests, 3 pass, 1 fail | 4 tests, 4 pass |
| Tracked sources, excluding the unrelated local inventory edit | 14 tests, 10 pass, 4 fail | 14 tests, 11 pass, 3 fail |

The root discovery command does not find this repository's tests. The documented
`-s tests` command exercises all 14. Neither full-suite run is green.

Read-only Git-tree checks load tracked modules and unchanged tests from Git
objects in memory. The after check substitutes only the routing fix. This
separates the pull request result from a pre-existing, uncommitted inventory
change, which remains untouched and is not included in this incident.

Classification and payload still fail in the working tree. Inventory also
fails without that local edit. These are existing failures, not new regressions.
Direct checks also pass for one zero-distance stop, all-zero alphabetical ties
with duplicate destinations, and a zero-distance stop reached later in a route.
Existing tests still cover missing-distance errors and an empty destination set.

## Follow-up actions

| Action | Owner | Due date |
| --- | --- | --- |
| Review the routing fix and this report. Do not merge during the scheduled run. | Delivery engineering | Before the next dispatch |
| Review the existing classification and payload pull requests separately. | Policy and payload owners | Before Christmas Eve |

## Management response

Santa approved zero-distance deliveries after Finance confirmed that zero
kilometres would not reduce the mileage reimbursement budget.
