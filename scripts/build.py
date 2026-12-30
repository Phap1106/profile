"""Package and validate the public static portfolio."""
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "portfolio"
TARGET = ROOT / "dist" / "profile"


class PageReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        element_id = attributes.get("id")
        if element_id:
            if element_id in self.ids:
                raise ValueError(f"Duplicate HTML id: {element_id}")
            self.ids.add(element_id)
        self.references.extend(attributes[key] for key in ("src", "href") if attributes.get(key))


def verify_reference(base, reference, ids=None):
    url = urlsplit(reference)
    if url.scheme or url.netloc:
        return
    if url.path.startswith("/"):
        raise ValueError(f"Root-relative URL breaks the Pages subpath: {reference}")
    if url.path:
        target = base / unquote(url.path)
        if not target.is_file() and not (target / "index.html").is_file():
            raise ValueError(f"Missing asset from {base}: {reference}")
    if not url.path and url.fragment and ids is not None and url.fragment not in ids:
        raise ValueError(f"Missing section: {reference}")


def build():
    if TARGET.exists():
        shutil.rmtree(TARGET)
    TARGET.mkdir(parents=True)
    for name in ("index.html", "deck.css", "deck.js", "twin.js", "ho-so.html", "ho-so.css", "sitemap.xml", "robots.txt"):
        shutil.copy2(SOURCE / name, TARGET / name)
    for verification_file in SOURCE.glob("google*.html"):
        shutil.copy2(verification_file, TARGET / verification_file.name)
    for name in ("assets", "vendor"):
        shutil.copytree(SOURCE / name, TARGET / name, ignore=shutil.ignore_patterns(".DS_Store"))

    for html in TARGET.glob("*.html"):
        page = PageReferences()
        page.feed(html.read_text(encoding="utf-8"))
        for reference in page.references:
            verify_reference(html.parent, reference, page.ids)
    ElementTree.parse(TARGET / "sitemap.xml")
    for stylesheet in TARGET.rglob("*.css"):
        for reference in re.findall(r"url\(\s*['\"]?([^'\")]+)", stylesheet.read_text(encoding="utf-8")):
            verify_reference(stylesheet.parent, reference.strip())
    for module in (TARGET / "twin.js", TARGET / "vendor" / "three.module.js"):
        imports = re.findall(r"""\bfrom\s+['"](\.[^'"]+)['"]""", module.read_text(encoding="utf-8"))
        for reference in imports:
            verify_reference(module.parent, reference)

    (TARGET / ".nojekyll").touch()
    print(f"Build verified: {len(list(TARGET.rglob('*.*')))} files in {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
