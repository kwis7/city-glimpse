# City Glimpse

**Explore local conversations by place and topic, with transparent evidence behind every result.**

By [@kwis7](https://github.com/kwis7) and [@leesflores](https://github.com/leesflores) · Authors & Contributors

City Glimpse turns preannotated conversations into an explorable place–topic view. Pick a place, follow a topic, inspect the supporting text, and see how each result was matched and scored. The browser demo runs locally with synthetic data; the Python package supports the same core data contract.

![Illustrated City Glimpse place-topic-conversation explorer](01_site_html/assets/preview.svg)

*Interface illustration using synthetic examples.*

[**Live demo ↗**](https://kwis7.github.io/city-glimpse/) · [Explore conversations](https://kwis7.github.io/city-glimpse/interface.html)

[![CI](https://github.com/kwis7/city-glimpse/actions/workflows/ci.yml/badge.svg)](https://github.com/kwis7/city-glimpse/actions/workflows/ci.yml)

## Try it in a minute

Download or clone the repository, then open **`01_site_html/index.html`** in your browser. No account, API key, Node installation or Python setup is needed for the demo. For a local web preview:

```bash
python -m http.server 8000 --directory 01_site_html
```

Open [localhost:8000](http://localhost:8000). Choose **Explore sample**, switch between Iowa City and Chicago, and open **Why this result?** on a conversation. Both cities use invented examples, not live Reddit records or real recommendations.

The [hosted demo](https://kwis7.github.io/city-glimpse/) is available now. You can also keep everything local using the instructions above.

## What you can do

| Explore | Understand | Reuse |
|---|---|---|
| Follow places into topics and conversations | Inspect match evidence and lexical-score contributions | Load your own CSVs and city labels locally |
| Try ready-made questions | Distinguish frequency from expertise | Use Python search, summaries and reply edges |
| Switch between two synthetic cities | See explicit sample and method boundaries | Run cross-runtime contract tests |

## Use Python

Python 3.10+ is required. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
python 02_code/examples/basic_usage.py
```

```python
from city_glimpse import load_city_data, search_smart_guide, build_reply_edges

data = load_city_data(
    "03_sample_data/sample/starting_data_with_topics.csv",
    "03_sample_data/sample/location_annotations.csv",
)
results = search_smart_guide(data, topic_id=7, keyword="downtown")
edges = build_reply_edges(data)
```

The example uses versioned synthetic CSVs. See the [input contract and guide](04_docs/user_manual.md) for validation rules and the [architecture](04_docs/architecture.md) for design tradeoffs.

## Why this project

The original Iowa City study explored how local conversations connect people, places and recurring questions. This release makes a bounded part of that work reusable: validated inputs, transparent retrieval, a browser-local explorer and a callable package.

The public package **consumes** topic and location annotations. It does not collect Reddit data, train LDA, infer representative city opinion, or identify experts. The [historical case study](04_docs/iowacity_case_study.md) is labeled separately from the reproducible synthetic examples.

## Verification

Node.js 22+ is required for browser-logic tests, but not for using the browser demo.

```bash
python -m pip install -e '.[dev]'
python -m unittest discover -s 02_code/tests -v
python scripts/check_site.py
python scripts/prepare_release.py --check
python -m build
```

CI defines Python 3.10, 3.12 and 3.14 jobs with Node 22, plus an installed-wheel smoke test outside the source checkout. A configured workflow is not evidence that a hosted run has passed; local verification and release limitations are recorded in [release readiness](04_docs/release_readiness.md).

## Find your way

- [User guide and schema](04_docs/user_manual.md)
- [Methods and limitations](METHODS.md)
- [Architecture and engineering decisions](04_docs/architecture.md)
- [Data and asset provenance](DATA_CARD.md)
- [Historical Iowa City case](04_docs/iowacity_case_study.md)
- [Contributing](CONTRIBUTING.md)
- [Maintainer release procedure](00_UPLOAD_GUIDE.md)

## License

Original code and documentation in this revision use [MITNC-1.0 (No Claude)](LICENSE). Earlier [Apache-2.0 releases](https://github.com/kwis7/city-glimpse/blob/b4bc137f76121243b42affe123ce7ac8d2761001/LICENSE) retain their original terms. Authors and contributors: **@kwis7 and @leesflores**. The public candidate excludes the original source corpus, coursework notebooks and legacy presentation images; see the data card for the exact boundary.
