# Data and asset card

## Public examples

The included Iowa City and Chicago example records are synthetic. They illustrate schema, filters, multiple topics, locations and reply relationships. User identifiers are fictional; text is not a quotation dataset. Real place names provide context but do not turn sample sentences into recommendations or claims about those places.

## Processing boundary

The static explorer reads selected files in the browser. It has no analytics, upload endpoint, model API, remote font dependency or account system. Serving the static files entails ordinary HTTP requests to that server. Optional Python labeler adapters are user-controlled and can have their own external-data behavior; they are not used by the demo.

## Excluded material

The release export allowlist excludes Git history, original coursework notebooks, source decks, original Reddit records and legacy images under `01_site_html/assets/ppt/`. Old screenshots are excluded too. These files may still exist in the local working repository or its history; the export is a separate content boundary and does not sanitize an existing remote repository.

## Asset provenance

New interface artwork is code-native HTML/CSS/SVG created for this release. Any new `demo-preview.png` is a capture of the synthetic-data interface. The original code and documentation by @kwis7 and @leesflores use [MITNC-1.0](LICENSE). No external photography or original presentation figure is required by the prepared public demo.

## Reusing the schema

Use only data you are entitled to process and share. Record collection period, transformations, annotation method and limitations. Minimize identifiers, review quotes for re-identification risk, and keep sensitive originals outside a public repository. Review topic labels when changing cities. Do not infer permission to redistribute a corpus from the software license.
