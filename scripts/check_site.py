"""Check the café page and its local links before publishing."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class SitePage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = set()
        self.ids = set()
        self.links = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        for key, value in attrs:
            if key == "id" and value:
                if value in self.ids:
                    self.errors.append(f"Duplicate HTML id: {value}")
                self.ids.add(value)
            if key in {"href", "src"} and value:
                self.links.append(value)


def main():
    root = Path(__file__).resolve().parents[1]
    page = SitePage()
    page.feed((root / "index.html").read_text(encoding="utf-8"))
    page.close()
    for tag in sorted({"html", "head", "title", "body", "main", "h1"} - page.tags):
        page.errors.append(f"Required HTML tag is missing: {tag}")
    for value in page.links:
        link = urlsplit(value)
        if link.scheme or link.netloc:
            continue
        if link.path:
            if not (root / unquote(link.path)).is_file():
                page.errors.append(f"Local file is missing: {value}")
        elif link.fragment and unquote(link.fragment) not in page.ids:
            page.errors.append(f"HTML anchor is missing: {value}")
    if page.errors:
        raise SystemExit("\n".join(page.errors))
    print("HTML, local files and page anchors passed the checks.")


if __name__ == "__main__":
    main()
