"""Check the curated reading files and links, using only the Python standard library."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
EDITION = DOCS / "research/faithful-virtual-time"
PDFS = {
    "what-a-virtual-clock-must-preserve.pdf": "8fdfe1f321833737bacdb72bb895df5adfc0a0cbc77db8a5ec5a8d49abeda0d3",
    "the-race-your-test-never-ran.pdf": "08b6e6bab210a6853dabb2301de34cad3f91db75dc6b5cc832da4655d9eafc9f",
}
FILES = {*PDFS, "README.md", "NOTICES.md", "CITATION.cff", "proofs.html",
         "the-race-your-test-never-ran.html", "four-presses.html"}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def check_selection():
    actual = {p.name for p in EDITION.iterdir()}
    unexpected = actual ^ (FILES | {"SHA256SUMS"})
    require(not unexpected, f"Missing or unexpected reading files: {sorted(unexpected)}")
    lines = []
    for name in sorted(actual):
        path = EDITION / name
        require(path.is_file() and not path.is_symlink(), f"Expected a regular file: {path}")
        if name == "SHA256SUMS":
            continue
        digest = sha256(path.read_bytes()).hexdigest()
        if name in PDFS:
            require(digest == PDFS[name], f"PDF differs from Edition 80 RC2: {name}")
        lines.append(f"{digest}  {name}\n")
    require((EDITION / "SHA256SUMS").read_bytes() == "".join(lines).encode(), "SHA256SUMS mismatch")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.links = []
        self.articles = self.images = 0
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            require(a["id"] not in self.ids, f"Duplicate id in {self.path}: {a['id']}")
            self.ids.add(a["id"])
        if "href" in a:
            require(tag == "a", f"External dependency in {self.path}")
            self.links.append(a["href"])
        if "src" in a:
            require(tag == "img" and a["src"].startswith("data:image/svg+xml;base64,"),
                    f"Unexpected resource in {self.path}")
            self.images += 1
        if tag == "article":
            self.articles += 1


def targets():
    for path in EDITION.glob("*.html"):
        page = Page(path)
        if path.name == "proofs.html":
            require((page.articles, page.images) == (23, 2), "Incomplete paper or supplement")
        yield path, page.links, page.ids
    report = DOCS / "technical-report"
    for path in [ROOT / "README.md", report / "README.md", report / "experiments/experiment-c/README.md",
                 *(DOCS / "guides").rglob("*.md"), *(DOCS / "research").rglob("*.md")]:
        text = path.read_text(encoding="utf-8")
        links = re.findall(r"\]\(([^)\s]+)\)", text)
        headings = re.findall(r"^#+ (.*)$", text, re.M)
        yield path, links, {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}


def check_links():
    pages = {path: (links, ids) for path, links, ids in targets()}
    checked = 0
    for path, (links, _) in pages.items():
        for link in links:
            url = urlsplit(link)
            master = re.fullmatch(r"/spankyed/apack-clock/(?:blob|tree)/master/(.+)", url.path)
            if url.netloc == "github.com" and master:
                target = ROOT / unquote(master[1])
            elif url.scheme == "https":
                continue  # External references are outside the offline check.
            else:
                require(not url.scheme and not url.netloc, f"Unexpected URL in {path}: {link}")
                target = (path.parent / unquote(url.path)).resolve() if url.path else path
            require(target.is_relative_to(ROOT) and target.exists(), f"Broken link in {path}: {link}")
            if url.fragment and target in pages:
                require(unquote(url.fragment) in pages[target][1], f"Broken anchor in {path}: {link}")
            checked += 1
    return checked


if __name__ == "__main__":
    check_selection()
    print(f"Verified {len(FILES)} reading files and {check_links()} local links.")
