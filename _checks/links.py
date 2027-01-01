"""Run python3 _checks/links.py [output] after jekyll build."""

import json
import re
from html import unescape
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
        self.redirect = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("http-equiv") == "refresh":
            self.redirect = attrs["content"].removeprefix("0; url=")
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.path, "duplicate ID", attrs["id"])
            self.ids.add(attrs["id"])
        for attr in ("href", "src"):
            if attr in attrs:
                self.links.append(attrs[attr])
        for source in attrs.get("srcset", "").split(","):
            if source.strip():
                self.links.append(source.split()[0])
        for target in attrs.get("aria-controls", "").split():
            self.links.append("#" + target)


root = Path(argv[1] if len(argv) > 1 else "_site")
pages = {}
for filename in root.rglob("index.html"):
    path = "/" + filename.relative_to(root).as_posix().removesuffix("index.html")
    pages[path] = Page(path)
    pages[path].feed(filename.read_text(encoding="utf-8"))

assert {"/", "/ru/", "/ru/docs/"} <= pages.keys(), "Build the site first"
redirects = {path: page.redirect for path, page in pages.items() if page.redirect}
assert redirects.get("/ru/drebedengi/") == "/ru/docs/drebedengi/", "Check jekyll-redirect-from"
for path, dest in redirects.items():
    assert dest in pages and dest not in redirects and dest in pages[path].links, (path, dest)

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
            assert dest not in redirects, (path, "link to old address", link)
            pending.append(dest)
            if target.fragment:
                assert unquote(target.fragment) in pages[dest].ids, (path, link)
        else:
            assert (root / dest.lstrip("/")).is_file(), (path, link)

unreachable = pages.keys() - seen - redirects.keys()
assert not unreachable, ("unreachable", unreachable)
# Examples in both translations must be messages tested by the application.
cases = json.loads((root / "protocol/settlements/v2.json").read_text(encoding="utf-8"))
messages = list(cases["samples"].values())
for step in cases["dialogue"]:
    messages.extend([step["request"], step["response"]])
for lang in ("ru", "en"):
    page = (root / lang / "docs/settlements/v2/index.html").read_text(encoding="utf-8")
    blocks = re.findall(r'<pre><code class="language-json">(.*?)</code></pre>', page, re.S)
    assert blocks, (lang, "missing example messages")
    for block in blocks:
        assert json.loads(unescape(block)) in messages, (lang, "untested protocol example", block)

print(f"OK: {len(seen)} pages, {len(redirects)} redirects, internal links and fragment IDs")
