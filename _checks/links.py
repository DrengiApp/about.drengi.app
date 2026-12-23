"""Run python3 _checks/links.py [output] after jekyll build."""

from html.parser import HTMLParser
from pathlib import Path
from sys import argv
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.path = path

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.path, "duplicate ID", attrs["id"])
            self.ids.add(attrs["id"])
        for attr in ("href", "src"):
            if attr in attrs:
                self.links.append(attrs[attr])


root = Path(argv[1] if len(argv) > 1 else "_site")
pages = {}
for filename in root.rglob("index.html"):
    path = "/" + filename.relative_to(root).as_posix().removesuffix("index.html")
    pages[path] = Page(path)
    pages[path].feed(filename.read_text(encoding="utf-8"))

assert "/" in pages and "/ru/" in pages, "Build the site first"
seen = set()
pending = ["/"]
while pending:
    path = pending.pop()
    if path in seen:
        continue
    seen.add(path)
    for link in pages[path].links:
        target = urlsplit(urljoin(path, link))
        if target.netloc and target.netloc != "about.drengi.app":
            continue
        dest = unquote(target.path)
        if dest in pages:
            pending.append(dest)
            if target.fragment:
                assert unquote(target.fragment) in pages[dest].ids, (path, link)
        else:
            assert (root / dest.lstrip("/")).is_file(), (path, link)

assert seen == pages.keys(), ("unreachable", pages.keys() - seen)
print(f"OK: {len(seen)} pages, internal links and fragment IDs")
