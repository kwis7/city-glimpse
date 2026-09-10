# Contributing

Authors and contributors: [@kwis7](https://github.com/kwis7) and [@leesflores](https://github.com/leesflores).

Start with a focused issue or change describing the user-visible problem. Keep the static demo usable without accounts or remote dependencies, and keep historical research distinct from the public synthetic examples.

For a behavior change, add a regression fixture that would fail before the fix. Changes shared by Python and JavaScript should update their common contract tests. Run:

```bash
python -m pip install -e '.[dev]'
python -m unittest discover -s 02_code/tests -v
python scripts/check_site.py
python scripts/prepare_release.py --check
```

Use Node 22+ for JavaScript tests. Check narrow-screen layout and keyboard operation for UI changes. Do not add raw conversation exports, private records, source decks, credentials or notebook outputs. Avoid new dependencies without a concrete need and license review.

Release/deployment changes require a maintainer review of the exact source and publication contents. The prepared Pages workflow is manual; it must not be used as a substitute for release approval.
