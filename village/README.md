# Santa Is Down: Gingerbread Operations Village

The canonical village sources and generated pages live in this repository.
Four gingerbread buildings explain the intentionally broken classification,
inventory, payload, and routing baseline. This is a static field guide, not
live monitoring or Python execution. The Python modules, tests, production log,
and their four intentional failures are unchanged.

## View the village

GitHub Pages serves the generated `site/` through the separate Village Pages
workflow. From the Santa repository root, preview the same files locally:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory village/site
```

Open <http://127.0.0.1:8765/> and stop the preview with Ctrl+C. You can also open
`village/site/index.html` directly. Browsing needs no JavaScript, npm, backend,
Python runtime, external fonts, analytics, or external network requests.

## Rebuild and verify

Use Python 3.10+ and a separately built dogbed binary. From the repository root:

```sh
DOGBED=/absolute/path/to/dogbed sh village/build.sh
python3 village/verify.py --exercise-build --dogbed /absolute/path/to/dogbed
```

If `dogbed` is already on PATH, both overrides are optional:

```sh
sh village/build.sh
python3 village/verify.py --exercise-build
```

The generator is [dogbed at commit 3f7a5c1](https://github.com/drawmeanelephant/dogbed/commit/3f7a5c11a62b77d6a96435ca9107aeb23a6e9c47).
The original generation used checksum-verified Zig 0.17.0; its compiler build
passed all five steps and its test suite passed all 47 tests. Build that tool
separately rather than adding compiler sources or dependencies to this Python
repository. The original dogbed example remains an unchanged snapshot.

`routes.txt` maps each route to `src/<route>.knap` and `data/<route>.json`.
Dogbed renders Knap through Textile into HTML. Local styles and artwork live in
`assets/`. The complete generated `site/` contains exactly 16 files: the five
HTML pages, the unchanged base CSS and village SVG, one CSS/SVG pair for each
incident, and the standalone `game/index.html`. Each incident loads its own
stylesheet after the shared base CSS. Rebuild and include generated files
whenever their sources change. Do not edit the generated output by hand.

## Play the bundled game

`game/index.html` is a self-contained Web-Decker build of **Gingerwick: The
Midnight Bake**, a short local point-and-click game made with Amazon Ergo 1.0.
It includes the Decker runtime, artwork, and all game scripts, so it needs no
server, account, or network. The village homepage links to it as
`game/index.html`, and it publishes at `/game/` on GitHub Pages.

The verifier treats the game as a separately pinned artifact: its SHA-256 must
match `GAME_SHA256`, it must contain the embedded Decker deck and title, and it
must not reference external runtime resources. The village's own pages remain
script-free. Rebuild and verify after replacing the game file:

```sh
cp /path/to/gingerwick.html village/game/index.html
# update GAME_SHA256 in village/verify.py, then:
DOGBED=/absolute/path/to/dogbed sh village/build.sh
python3 village/verify.py --exercise-build --dogbed /absolute/path/to/dogbed
```

The cottage is a policy ledger, the warehouse a stockbook, the weighbridge a scale
ticket, and dispatch a star chart. Each has a separate Knap composition and local
illustration. The home HTML, base stylesheet, and village illustration remain
byte-identical to the original published village.

The build stages all pages and assets and verifies the whole result before
replacing `site/`. A render or verification failure preserves every previous
HTML and asset byte. Publication uses directory renames with ordinary failure
and signal rollback, not an atomic directory exchange. Run one build at a time.

The standard-library verifier checks local paths and fragments, named map and
text links, returns, metadata, image alt text, incident sections, and the absence
of scripts or external resources. `--exercise-build` also checks deterministic
output, late-route partial output, real invalid JSON, and failed-first-build
preservation in temporary copies after mutating all ten source assets. It checks
each route's own stylesheet and illustration, resolves IDs within every SVG,
and enforces the three immutable home-file hashes.

## Publish through this repository

`.github/workflows/village-pages.yml` validates and uploads only `village/site/`.
It deploys on a `main` push that changes village files or the workflow, and it
supports manual dispatch. The Pages artifact has no build-time dependencies.
Source regeneration stays separate from deployment.

The existing Python test workflow remains independent and truthfully reports
the four intentional failures. The Pages workflow does not skip, weaken, or
depend on those tests.

## Review and provenance

Four additional page agents worked in parallel on the cottage ledger, warehouse
stockbook, weighbridge ticket, and dispatch star chart. Each owned only its Knap,
JSON, CSS, and SVG files. Integration owns the shared build and generated output.
The 15-file redesign passed factual, asset, dual-width readability, and visual
review. Native pointer and Tab/Enter checks covered all eight home links and
return paths. A replacement reviewer inspected all four native 399px captures,
four desktop 1440px iframe captures, the contact sheet, and routing focus, with
no blocking findings. The earlier native-input results were retained as verified
handoff evidence, not claimed as a new rerun.

Three Workstream agents built SVG/CSS artwork, Knap/JSON content, and the
reproducible build in parallel. A coordinator integrated their separate scopes.
A separate browser reviewer exercised every building and text link, all returns,
native Tab and Enter, visible focus, and narrow layouts.

All five pages had no horizontal overflow at native 399px and same-origin iframe
widths of 390px and 1440px. Desktop pointer and focus checks used the actual
1440px page in a scaled iframe, not a native desktop viewport. The desktop
screenshot crops only blank space; the 399px screenshot is unmodified. All
referenced assets loaded locally. One browser-default `/favicon.ico` request
returned 404 because the page declares no favicon.

Screenshots and detailed browser notes are delivered separately after visual
review, never in the Git commit or deployed page assets. No Guildmas submission
has been made.
