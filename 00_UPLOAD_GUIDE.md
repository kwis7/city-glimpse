# Maintainer release procedure

This procedure prepares **City Glimpse 0.2.0**. It does not authorize publication.

## 1. Verify the exact candidate

Run the tests, static reference check, wheel build and installed smoke described in `README.md`. Check the browser at desktop and narrow widths. Read `04_docs/release_readiness.md` for actual validation and remaining limits.

## 2. Produce a history-free content candidate

From the repository root, choose a new output directory outside the checkout:

```bash
python scripts/prepare_release.py --check
python scripts/prepare_release.py --output /path/to/new/city-glimpse-public
```

The script refuses to overwrite an existing export. It copies only explicitly allowed current files and creates `RELEASE_MANIFEST.json` with file sizes and SHA-256 hashes. Git history, old presentation figures, notebooks and raw corpora are excluded. Review the artifact contents and manifest before any external action. An export does not sanitize the source repository's reachable history.

## 3. Resolve the publication target

Do not simply make an old repository public if its history has not been cleared. The prepared content can seed a separately approved clean repository/history, or be applied to an existing repository only after a specific history decision. Preserve both authors' attribution. No force push, repository replacement or destructive cleanup is implied by this procedure.

## 4. Obtain final approval

Present the exact source/artifact hash, destination repository, visibility, branch strategy and Pages deployment action. Publication, Git writes and changing visibility happen only after explicit approval. Authors & Contributors: @kwis7 and @leesflores. Per the project owner's confirmation on 2026-09-09, Lee agrees to publication; this does not replace approval of the final candidate or resolve old Git history.

## 5. Publish only the reviewed site

The Pages workflow is manual (`workflow_dispatch`), defaults to `approved=false`, and only runs on `main` when explicitly approved. It repeats tests and uses the allowlisted export's `01_site_html/` as its artifact. Configure GitHub Pages to use Actions only as part of the approved deployment. The `github-pages` environment should require the intended branch and reviewer where supported.

After successful deployment, verify the public URL in a signed-out browser, check navigation/import/sample switching and update the repository Homepage and README demo link. Record actual hosted CI/deployment results rather than assuming them from local checks.

References: [GitHub Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages), [Python project metadata](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/).
