# Incident: Gift packaging omitted from sleigh payload

- **Status:** Remediated on the proposed branch; not merged or shipped
- **Severity:** SEV-2, potential unsafe dispatch approval in this fictional system
- **Date and time (UTC):** 2026-12-02T17:59:08Z
- **Owner:** North Pole Night Shift
- **Affected system:** `north_pole.payload`
- **Impact:** Wrapped gifts can exceed sleigh capacity while the manifest approves dispatch. This risks flight safety, cargo rework, and Christmas delivery delays. The fictional production log records a 75 kg scale reading against a 60 kg manifest. No actual delivery loss or real-world incident is established.

## Summary

`payload_weight` counted toy mass but omitted packaging mass. The capacity check uses this total, so it could approve an overloaded sleigh. One calculation now includes both masses before multiplying by parcel quantity. No other module, test, assertion, or workflow changed.

## Detection and evidence

The 2025-12-24T22:19:11Z fictional log reports `scale_kg=75 manifest_kg=60` and fifteen kilograms of gift boxes. The existing `test_packaging_counts_for_each_parcel` independently expects three 2.0 kg toys with 0.5 kg packaging each to weigh 7.5 kg; the baseline returned 6.0 kg.

The following synthetic dispatch reproduces the logged totals. Its quantities and 70 kg capacity are chosen for reproduction, not facts recorded in the log:

```sh
python3 - <<'PY'
from north_pole.payload import Parcel, payload_weight, fits_sleigh

cargo = [Parcel(2.0, 0.5, 30)]
print(payload_weight(cargo), fits_sleigh(cargo, 70))
PY
```

Before: `60.0 True`. After: `75.0 False`. Physical arithmetic is `(2.0 + 0.5) * 30 = 75.0 kg`, including 15.0 kg of packaging.

No existing pull requests were found before this change. Local `main` matched `origin/main`.

## Timeline (UTC)

- **2026-12-02T17:59:08Z:** Scheduled run started.
- **By 2026-12-02T17:59:53Z:** Reviewed contracts and production logs, checked for duplicate pull requests, and observed all four baseline failures.
- **By 2026-12-02T18:00:46Z:** Reproduced unsafe dispatch approval, corrected the calculation, and completed post-change tests.

## Cause and contributing factors

The first incorrect operation was `parcel.toy_kg * parcel.quantity` in `payload_weight`. The public contract explicitly includes packaging for every parcel, but the expression never read `packaging_kg`.

`fits_sleigh` correctly compares the total against capacity with an inclusive boundary. Its input total was wrong; adding a separate capacity guard would leave the underlying manifest defect intact. Existing zero-packaging tests could not expose the omission, while the existing packaging test did expose it.

## Resolution and verification

Changed only the calculation to `(parcel.toy_kg + parcel.packaging_kg) * parcel.quantity`.

| Check | Before | After |
| --- | --- | --- |
| Required `python -m unittest discover -v` | 0 tests; `NO TESTS RAN`; exit 5 | 0 tests; `NO TESTS RAN`; exit 5 |
| Documented full suite: `python3 -m unittest discover -s tests -v` | 14 tests: 10 pass, 4 fail; exit 1 | 14 tests: 11 pass, 3 fail; exit 1 |
| Payload suite: `python3 -m unittest discover -s tests -p 'test_payload.py' -v` | 3 tests: 2 pass, 1 fail; exit 1 | 3 tests pass; exit 0 |
| Existing packaging regression | Expected 7.5 kg; received 6.0 kg | Expected and received 7.5 kg |
| Synthetic 75 kg dispatch at 70 kg capacity | Incorrectly approved | Rejected |

Bare discovery does not recurse into this repository's non-package `tests/` directory in the installed interpreter. It is not evidence of a passing suite. The documented explicit start directory runs the real tests; discovery configuration was left unchanged to keep this incident focused.

Ten additional direct assertions passed after the fix, covering logged weight totals, rejection above capacity, exact and just-below capacity boundaries, packaging-only cargo, mixed quantities, iterators, and empty cargo.

The three remaining failures are unchanged: `test_threshold_is_nice`, `test_reserve_all_available_units`, and `test_colocated_stop_is_visited_first`. The full suite remains red; no new failures appeared. All existing tests and assertions are preserved.

## Follow-up actions

| Action | Owner | Due date |
| --- | --- | --- |
| Review and merge the focused pull request through normal review | Payload maintainer | Before the next dispatch |
| Investigate the three unrelated existing failures in separate changes | North Pole Night Shift | Subsequent runs |

## Management response

Santa proposed classifying gift boxes as weightless holiday spirit. Mrs. Claus declined the accounting policy and asked Finance to stop depreciating gravity.
