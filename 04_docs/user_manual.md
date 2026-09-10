# Using City Glimpse

## Explore the sample

Open `01_site_html/index.html`, then choose Explore sample. Use the city selector for Iowa City or Chicago. All built-in conversations are invented examples. Pick a preset or place, narrow the topic, and inspect a conversation's **Why this result?** details.

The lexical sentiment score is a word-list signal. Author activity is a count of posts/comments, not expertise. Dataset totals and filtered results have distinct scopes. If search expands beyond a requested topic, the interface explains it.

## Bring your own data

Expand the import controls and choose a conversation CSV plus optional annotation/configuration files as offered by the interface. Files are read in your browser. Validation happens before the active dataset is replaced; if an import fails, correct the reported field and retry. The built-in examples and downloadable templates show the supported schema.

Conversations:

| Column | Required | Contract |
|---|---|---|
| `text_id` | Yes | Nonempty unique ID, treated as text; surrounding whitespace removed |
| `author` | Yes | Nonempty identifier; use an appropriate pseudonym for nonpublic data |
| `full_post_text` | Yes | Nonempty text |
| `dominant_topic` | Yes | Integer >= 0; blank is invalid, not topic 0 |
| `location` | No | Place annotation retained unless a nonempty separate annotation overrides it |
| `sentiment_score` | No | Finite number in [-1, 1]; absent/blank recomputes the lexical score |
| `target_id` | For reply edges | Parent conversation ID; unresolved parents do not generate edges |
| `interaction_type` | For reply edges | `reply_to_post` or `reply_to_comment`; other rows are not replies |
| `topic_contribution` | No | Finite number in [0, 1]; absent/blank becomes 0; not proof of correctness |
| `timestamp` | No | Optional upstream date metadata |

Annotations:

| Column | Required | Contract |
|---|---|---|
| `text_id` | Yes | Unique, nonempty conversation ID |
| `location` or `locations` | Yes | One annotation cell per ID; may contain a list-like place string |

Repeated IDs are rejected even if the rows look identical. Combine multiple annotations into one cell before importing. Nonempty annotation values override existing places; blank or unmatched annotations retain the original value. Deleted-author records are removed by default in the package and browser; Python can explicitly set `drop_deleted_authors=False`.

## City configuration

The browser accepts an optional JSON configuration. Without reviewed names, custom topic IDs should use neutral labels such as Topic 42.

```json
{
  "city": "Example City",
  "topicNames": {"42": "Parks and public spaces", "43": "Transit"},
  "targets": {"Central Park": ["central park"]},
  "presets": [{"label": "Explore parks", "keyword": "park", "topicId": 42}]
}
```

Use the included configurations under `03_sample_data/sample/` and `03_sample_data/chicago/`. Chicago uses distinct IDs 20–22 to demonstrate that the interface does not rely on Iowa City's numbering. Labels are reviewed input metadata, not automatically validated inference.

## Python workflow

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python 02_code/examples/basic_usage.py
```

```python
from city_glimpse import load_city_data, search_smart_guide, summarize_business_targets

data = load_city_data(
    "03_sample_data/chicago/starting_data_with_topics.csv",
    "03_sample_data/chicago/location_annotations.csv",
)
results = search_smart_guide(data, keyword="logan", limit=10)
summary = summarize_business_targets(
    data, {"Logan Square": ["logan square"]},
    topic_names={20: "Neighborhood food", 21: "Getting around", 22: "Parks & community"},
)
```

For search, `None`, an empty topic value or `"all"` means no topic filter. A result limit must be a positive integer. Ranking ties use conversation ID for a stable order; identical text is collapsed after ranking. If topic+keyword has no results, the existing package API falls back to keyword matching across topics and sets `match_scope` accordingly.

Use `suggest_topic_labels(data, method="keyword")` for offline draft labels. Suggestions are marked `needs_review=True`. User-provided LLM/BERTopic adapters can extend this process, but their data transmission and dependency behavior are outside the static demo.

## Developer checks and benchmark

```bash
python -m pip install -e '.[dev]'
python -m unittest discover -s 02_code/tests -v
python scripts/check_site.py
python 02_code/examples/benchmark_synthetic.py --rows 10000 --repeats 5
```

Node 22+ must be on PATH for JS tests; `NODE_BINARY` is an explicit test override. Benchmark data is generated deterministically and contains no real conversations. Timings describe the machine and package environment used; they are not a throughput guarantee.
