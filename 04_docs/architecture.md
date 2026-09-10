# Architecture and tradeoffs

## Flow

```text
Synthetic samples or user-selected CSVs + optional city configuration
    ↓ required columns, unique IDs, values and cardinality checks
One canonical row per conversation, with optional place enrichment
    ↓ topic filter + literal text/place matching
Deterministic ranking and distinct supporting conversations
    ↓
Browser: linked place/topic exploration + result evidence
Python: callable search, target summaries, resolved reply-edge counts
```

## Deliberate choices

| Decision | Benefit | Cost / boundary |
|---|---|---|
| Static HTML/CSS/JavaScript | Opens without accounts, a backend or API keys; local file processing | Browser memory limits; no shared state or server-side indexing |
| Python with pandas | Composable analysis interface and familiar tables | Separate runtime dependency |
| Strict schema and unique IDs | Invalid enrichment cannot silently inflate counts | Users must consolidate repeated annotations before import |
| Explicit lexical score | Inspectable baseline without model calls | Negation, sarcasm and multilingual limits |
| City configuration | Same explorer can show distinct topic systems | Labels remain human interpretation |
| Shared golden fixtures | Detects drift between Python and JavaScript | Does not mathematically prove complete equivalence |
| Allowlisted release export | Exact hashable content boundary without altering old history | Existing repository history needs a separate publication decision |

## Testing layers

Unit and regression tests cover normalization, bad inputs, merge identity, search and reply behavior. Shared fixtures exercise both runtimes with the same expected results. Static checks validate local references. A separate virtual environment installs the built wheel and imports it with isolated Python mode. Browser walkthroughs check the actual controls and responsive layout.

These layers answer different questions. Hosted CI status and actual deployment are recorded only after those operations occur. A local test pass does not certify data privacy, scientific validity or the remote site.

## Performance

A deterministic synthetic benchmark lives under `02_code/examples/`. The [recorded local run](benchmark-results.json) used 10,000 rows and five repetitions on CPython 3.14.6 / pandas 3.0.5 / macOS arm64: median CSV load 25.74 ms and search 2.31 ms. The record includes the imported implementation hash; these are local synthetic-workload timings, not production claims. Its output records input size, repeat count and environment. Measure on the intended environment before choosing larger-than-memory processing, browser workers or an index. The present release makes no production-scale throughput guarantee.

## Extension points

Use reviewed input annotations, a city configuration and package functions before adding a service. Optional topic-label adapters must preserve `needs_review=True`. If a new ranking model is introduced, retain the lexical baseline and evaluate against a documented labeled set; do not replace evidence with a model-confidence label.
