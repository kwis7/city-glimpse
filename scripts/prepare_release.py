"""Create a history-free, allowlisted candidate. Never touches Git or publishes.

Unknown files are excluded. Review the emitted manifest; this check is not a
substitute for human content/license review or full Git-history clearance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = {
    "README.md", "LICENSE", "pyproject.toml", "requirements.txt", ".gitignore",
    "CONTRIBUTING.md", "METHODS.md", "DATA_CARD.md", "00_UPLOAD_GUIDE.md",
}
PATTERNS = (
    ".github/workflows/*.yml", "01_site_html/*.html", "01_site_html/assets/*.css",
    "01_site_html/assets/*.js", "01_site_html/assets/*.svg",
    "01_site_html/assets/demo-preview.png", "01_site_html/assets/examples/*/*.csv",
    "01_site_html/assets/examples/*/*.json", "01_site_html/data/*.csv",
    "01_site_html/data/*.json", "01_site_html/data/*/*.csv", "01_site_html/data/*/*.json",
    "02_code/city_glimpse/*.py", "02_code/tests/*.py", "02_code/fixtures/*.json",
    "02_code/examples/*.py", "03_sample_data/sample/*.csv", "03_sample_data/sample/*.json",
    "03_sample_data/chicago/*.csv", "03_sample_data/chicago/*.json",
    "04_docs/*.md", "04_docs/*.json", "scripts/*.py",
)
# Paths only are reported for suspected credentials. Never echo matched values.
SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(rb"github_pat_[A-Za-z0-9_]{40,}"),
    re.compile(rb"AKIA[A-Z0-9]{16}"),
)

def selected():
    paths = {ROOT / name for name in ROOT_FILES}
    for pattern in PATTERNS:
        paths.update(ROOT.glob(pattern))
    files = sorted(paths)
    for path in files:
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            raise ValueError(f"Missing or unsafe release input: {path.relative_to(ROOT)}")
        if path.stat().st_size > 5_000_000:
            raise ValueError(f"Oversized release input: {path.relative_to(ROOT)}")
        if any(check.search(path.read_bytes()) for check in SECRET_PATTERNS):
            raise ValueError(f"Credential-pattern review required: {path.relative_to(ROOT)}")
    # Ensure all relative HTML/CSS assets survive the allowlist, not merely exist in the checkout.
    from check_site import References
    from urllib.parse import unquote, urlsplit
    chosen = set(files)
    for path in files:
        if path.suffix == ".html":
            parser = References()
            parser.feed(path.read_text(encoding="utf-8"))
            refs = parser.links
        elif path.suffix == ".css":
            refs = re.findall(r"url\(['\"]?([^'\")]+)", path.read_text(encoding="utf-8"))
        else:
            continue
        for ref in refs:
            url = urlsplit(ref)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (path.parent / unquote(url.path)).resolve()
            if target not in chosen:
                raise ValueError(f"Release link points outside allowlist: {path.relative_to(ROOT)} -> {ref}")
    return files

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--output", type=Path)
    args = parser.parse_args()
    files = selected()
    manifest = {
        "schema": "city-glimpse-release-manifest/v1",
        "history_included": False,
        "publication_authorized": False,
        "scope": "Explicit current-file allowlist; no legacy screenshots, notebooks, raw corpus, or Git history",
        "files": [{"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size,
                   "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],
    }
    if args.output:
        output = args.output.resolve()
        if output == ROOT or ROOT.is_relative_to(output) or output.exists():
            raise ValueError("Output must be a new directory, not the source or its ancestor; existing exports are never overwritten")
        output.mkdir(parents=True)
        for source in files:
            target = output / source.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        (output / "RELEASE_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"selected_files": len(files), "history_included": False,
                      "output_created": bool(args.output), "publication_authorized": False}))
if __name__ == "__main__":
    main()
