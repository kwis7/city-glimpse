"""Check local HTML/CSS references without running a server or making requests."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "01_site_html"
class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"href", "src"} and value:
                self.links.append(value)
            if key == "id":
                self.ids.add(value)

def main():
    errors = []
    checked = 0
    for page in sorted(SITE.rglob("*.html")):
        parser = References()
        parser.feed(page.read_text(encoding="utf-8"))
        for reference in parser.links:
            url = urlsplit(reference)
            if url.scheme or url.netloc:
                continue
            target = (page.parent / unquote(url.path)).resolve() if url.path else page
            if not target.is_relative_to(ROOT) or not target.exists():
                errors.append(f"{page.relative_to(ROOT)}: missing/outside target {reference}")
            elif url.fragment and target.suffix == ".html":
                other = References()
                other.feed(target.read_text(encoding="utf-8"))
                if unquote(url.fragment) not in other.ids:
                    errors.append(f"{page.relative_to(ROOT)}: missing anchor {reference}")
            checked += 1
    for css in SITE.rglob("*.css"):
        for ref in re.findall(r"url\(['\"]?([^'\")]+)", css.read_text(encoding="utf-8")):
            if not urlsplit(ref).scheme and not (css.parent / ref).exists():
                errors.append(f"{css.relative_to(ROOT)}: missing CSS asset {ref}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Static links passed: {checked} local HTML references; CSS assets checked")
if __name__ == "__main__":
    main()
