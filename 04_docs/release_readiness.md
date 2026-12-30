# Release readiness — 0.2.0 candidate

Status: published on 2026-09-09 after explicit project-owner approval.

Repository: https://github.com/kwis7/city-glimpse

Live demo: https://kwis7.github.io/city-glimpse/

Initial release source: `5502c161f3ce40116e14fe5eb78a983a3ffbf526`.

[Hosted CI](https://github.com/kwis7/city-glimpse/actions/runs/34424485392) succeeded for Python 3.10, 3.12 and 3.14. [Pages build and deployment](https://github.com/kwis7/city-glimpse/actions/runs/34424531531) succeeded. The live homepage, explorer and Chicago switch were exercised in a browser. Subsequent documentation-only updates do not change the deployed site assets.

## Implemented scope

- Unique conversation IDs, validated fields and safe location enrichment.
- Shared Python/JavaScript search fixtures, numeric contribution handling, deterministic ordering and portable Node discovery.
- Responsive place → topic → conversation exploration, two synthetic cities, local CSV/config import and result evidence.
- Human-readable scope/counts, accessible result/error status, keyboard form submission and collapsed mobile exploration controls.
- Methods/data/architecture documentation, authorship and a measured synthetic benchmark.
- Build metadata, isolated wheel smoke, declared CI and manually approved Pages workflow.
- History-free release export with an explicit file allowlist and SHA-256 manifest.

## Local verification — 2026-09-09

| Check | Actual result | Boundary |
|---|---|---|
| Python/Node regression suite | 21 tests passed during integration; includes shared contract, numeric-ranking and sample/config drift regressions | Local runtime; final export rerun recorded in handoff |
| Static local references | 42 HTML references passed; CSS targets checked | No remote URL availability assertion |
| Responsive browser checks | index, explorer, guide and about: document width equals viewport at 360, 390, 768 and 1280px | In-app browser, not every browser/device |
| Interaction walkthrough | All-topic search, downtown → topic → evidence, Chicago switch, Enter submission, no-result recovery | Actual browser controls exercised |
| Import walkthrough | Invalid CSV reports missing text_id and preserves dataset; valid Chicago conversation CSV imports eight rows with neutral Topic 20–22 labels | Valid standalone conversations file tested; separate config selected through built-in-city path |
| Import deep link | Homepage import URL opens the disclosure automatically | Checked in browser |
| Browser logs | No error/warning entries in final inspected log | Bounded walkthrough, not a universal runtime guarantee |
| Build/install | sdist and wheel built; wheel installed offline into a new venv and imported using Python -I | macOS arm64 / Python 3.14; clean Linux CI not yet run |
| Benchmark | Installed package: 10,000 synthetic rows, five repetitions; 25.74 ms load / 2.31 ms search median | See benchmark-results.json for actual environment and imported code hash |
| Independent review | Core and export corrections rechecked; exact temporary manifest/file-set/hash verification passed | Final frozen artifact rechecked separately |

## Approval and publication destination

The project owner confirmed that Lee agrees to publication. Both **@kwis7** and **@leesflores** are authors and contributors; no individual-role attribution is inferred. The original candidate used Apache-2.0. The current version uses [MITNC-1.0](../LICENSE).

Published destination: a new clean `kwis7/city-glimpse` repository, with the existing `kwis7/your-city-in-a-glimpse` repository retained privately. Project URL metadata reflects the new destination. This approach avoids rewriting or exposing the old Git history.

The user explicitly approved the new public repository, initial Git commit/push and Pages deployment. Those actions are complete; the original repository was not modified.

## Residual boundaries

- Existing Git history is unchanged and uncleared. Its notebook bodies and private originals were not opened.
- The clean export excludes notebooks, old presentation assets, old screenshots and all Git history. It does not sanitize any old remote.
- Selected-pattern credential scanning is not universal secret detection. Historical aggregate figures remain clearly labeled unverified for this release.
- Hosted CI and deployment results are linked above. Browser verification covered core sample exploration, not every possible custom dataset or browser.
- No PyPI publication is prepared or implied.
