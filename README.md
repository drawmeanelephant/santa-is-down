# santa-is-down

**North Pole Logistics Engineering** · Internal production repository · Seasonal criticality: perpetual

Santa's delivery platform coordinates a global overnight operation with four small Python modules, a finite toy supply, and an organizational chart that has somehow become an infrastructure dependency. This repository contains the local, in-memory core used to plan a packing run. There are no network services, credentials, databases, or third-party packages to install.

> **Current operational posture:** The test suite contains four known failures, one per system. CI reports them as failures. They are left in place for an independent investigation; please do not mistake a red build for a festive theme.

## Quick start

Requires Python 3.10 or newer. From the repository root:

```sh
python3 -m unittest discover -s tests -v
```

The suite currently runs 14 tests: 10 pass and 4 fail. A nonzero exit status is expected until the incidents are investigated and fixed. GitHub Actions runs the same suite on every push and pull request. The North Pole has chosen to call this continuous visibility.

Try the core locally:

```python
from north_pole.inventory import Inventory
from north_pole.payload import Parcel, fits_sleigh
from north_pole.routing import plan_route
from north_pole.classification import classify

stock = Inventory({"train": 10})
stock.reserve("train", 2)
cargo = [Parcel(toy_kg=2.0, packaging_kg=0.0, quantity=2)]
route = plan_route("Depot", ["Oslo"], {("Depot", "Oslo"): 1200})
print(stock.available("train"), fits_sleigh(cargo, 10), route, classify(80))
```

## Gingerbread operations village

Visit the [live gingerbread village](https://drawmeanelephant.github.io/santa-is-down/)
or read the [sources and build guide](village/README.md). A separate GitHub Pages
workflow publishes its generated static pages. The Python baseline and its four
intentional failures remain unchanged.

Preview the village from this repository root:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory village/site
```

Open <http://127.0.0.1:8765/>. The village uses only local HTML, CSS, and SVG.

## System map

```mermaid
flowchart LR
    Orders["Delivery manifest"] --> Policy["Naughty / nice\nclassification"]
    Policy --> Stock["Toy inventory\nreservation"]
    Stock --> Cargo["Sleigh payload\nweight check"]
    Cargo --> Route["Reindeer route\nnearest neighbor"]
    Route --> Flight["Christmas Eve dispatch"]
    Management["Executive steering committee"] -. "adds urgency" .-> Flight
    Logs["Production logs"] -. "offers clues" .-> Policy
    Logs -. "offers clues" .-> Stock
    Logs -. "offers clues" .-> Cargo
    Logs -. "offers clues" .-> Route
```

This diagram shows the operational handoffs, not a network of running services. Modules are independent and can be called directly. A caller owns orchestration and persists any state it needs. Routing uses a greedy nearest-neighbor heuristic, not a globally optimal tour: provide a distance for every directed pair the route may query, including both directions for symmetric distances. The start is included, duplicates are collapsed, alphabetical order breaks ties, and the route does not return to the start. Parcel weights and capacity are in kilograms; inventory lives only for the lifetime of its object.

## Repository directory

- `north_pole/` — routing, classification, inventory, and payload calculations.
- `tests/` — executable behavior specifications, including the four open failures.
- `logs/production.log` — fictional excerpts from the last dispatch window.
- `incidents/REPORT_TEMPLATE.md` — blank incident template; no incident reports have been filed.
- `village/` — canonical static gingerbread village sources, generated site, and build guide.
- `AGENTS.md` — navigation and engineering conventions for humans and coding agents.
- `CONTRIBUTING.md` — the team's contribution process, as remembered by its remaining on-call elf.

## Organization

| Role | Accountability |
| --- | --- |
| Santa, Chief Executive and Acting Change Advisory Board | Vision, final approvals, and last-minute scope changes |
| Mrs. Claus, Chief Operating Officer and Actual Escalation Path | Everything that survives a meeting |
| Head Elf of Delivery Velocity | Estimates, revised estimates, and an unstaffed hiring plan |
| Principal Reindeer Reliability Officer | Flight safety; reports to a committee that meets after takeoff |
| Junior Elf, Platform and All Other Systems | Implementation, on-call, security, procurement, and the snacks budget |
| Board Observer, Snowman | Independent oversight until spring |

## Service level agreement

The board promises **99.999% delivery availability between 23:59 and midnight on December 24**, measured in a spreadsheet owned by Santa. The operational team has neither agreed to the measurement window nor found the spreadsheet. Historical targets are routinely missed; management records those periods as "unplanned periods of accelerated learning." No real delivery guarantee is implied by this fictional repository.

## Investigating an incident

Start with the failing behavior and its public contract, then compare the fictional [production log](logs/production.log) with the code and tests. Capture evidence and impact in a new report based on [the template](incidents/REPORT_TEMPLATE.md). The log is a clue, not a complete diagnosis. Please keep the audit trail more durable than the sleigh's change-control process.
