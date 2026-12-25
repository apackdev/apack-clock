"""Check the curated reading files and links, using only the Python standard library. The optional push hook also uses Git."""
from argparse import ArgumentParser
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
RESEARCH = DOCS / "research"
EDITION = RESEARCH / "faithful-virtual-time"
PDFS = {
    "what-a-virtual-clock-must-preserve.pdf": "8fdfe1f321833737bacdb72bb895df5adfc0a0cbc77db8a5ec5a8d49abeda0d3",
    "the-race-your-test-never-ran.pdf": "08b6e6bab210a6853dabb2301de34cad3f91db75dc6b5cc832da4655d9eafc9f",
}
FILES = {*PDFS, "README.md", "NOTICES.md", "CITATION.cff", "proofs.html",
         "the-race-your-test-never-ran.html", "four-presses.html"}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def allowed_paths():
    return {RESEARCH / "README.md"} | {EDITION / name for name in FILES | {"SHA256SUMS"}}


def check_selection():
    # Also works in a source download without .git. Finder metadata is never allowed in Git.
    for folder in (DOCS, RESEARCH, EDITION):
        require(folder.is_dir() and not folder.is_symlink(), f"Expected a real directory: {folder}")
    expected = allowed_paths()
    for path in RESEARCH.rglob("*"):
        if path == EDITION:
            continue
        require(path.is_file() and not path.is_symlink(), f"Unexpected research entry: {path}")
        require(path in expected or path.name == ".DS_Store", f"Unexpected research file: {path}")
    for path in expected:
        require(path.is_file(), f"Missing research file: {path}")
    lines = []
    for name in sorted(FILES):
        path = EDITION / name
        digest = sha256(path.read_bytes()).hexdigest()
        if name in PDFS:
            require(digest == PDFS[name], f"PDF differs from Edition 80 RC2: {name}")
        lines.append(f"{digest}  {name}\n")
    require((EDITION / "SHA256SUMS").read_bytes() == "".join(lines).encode(), "SHA256SUMS mismatch")


def git(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT)
    except subprocess.CalledProcessError:
        raise SystemExit("Could not inspect outgoing history. Check that the remote tip is available locally.")


def check_push(updates):
    """Read Git's pre-push records. Inspect committed paths even when the checkout is clean."""
    allowed = {p.relative_to(ROOT).as_posix().encode() for p in allowed_paths()}
    checked = set()
    for update in updates:
        _, local, _, remote = update.split()
        if not local.strip("0"):  # Deleting a ref sends no commits.
            continue
        require(git("rev-parse", "--is-shallow-repository").strip() == b"false",
                "A full checkout is required to check outgoing history.")
        # A new remote ref has no base. Inspect its full history, including merged branches.
        revisions = [local] if not remote.strip("0") else [local, "^" + remote]
        for commit in git("rev-list", *revisions).decode().splitlines():
            if commit in checked:
                continue
            checked.add(commit)
            # Earlier commits may predate this edition. Only additions outside the list
            # and non-regular entries are forbidden, even if a later commit removes them.
            for entry in git("ls-tree", "-rz", commit, "--", "docs/research").split(b"\0"):
                if entry:
                    meta, path = entry.split(b"\t", 1)
                    require(path in allowed and meta.startswith(b"100644 blob "),
                            f"Unexpected research entry in {commit}: {path!r}")
    print(f"Checked research paths in {len(checked)} outgoing commits.")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.links = []
        self.articles = self.images = 0
        html = path.read_text(encoding="utf-8")
        if path.name == "proofs.html":
            shell = '<pre class="sourceCode sh">'
            label = r'<aside class="archive-note"><strong>Private archive only</strong>.*?</aside>\s*'
            require(html.count(shell) == len(re.findall(label + re.escape(shell), html)) == 10,
                    "Each of the ten shell blocks needs its own private archive label")
        self.feed(html)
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
            master = re.fullmatch(r"/apackdev/apack-clock/(?:blob|tree)/master/(.+)", url.path)
            if url.netloc == "github.com" and master:
                target = ROOT / unquote(master[1])
            elif url.scheme == "https":
                continue  # External references are outside the offline check.
            else:
                require(not url.scheme and not url.netloc, f"Unexpected URL in {path}: {link}")
                target = (path.parent / unquote(url.path)).resolve() if url.path else path
                if path.suffix == ".html":
                    require(target.is_relative_to(EDITION), f"Link leaves the reading folder: {link}")
            require(target.is_relative_to(ROOT) and target.exists(), f"Broken link in {path}: {link}")
            if url.fragment and target in pages:
                require(unquote(url.fragment) in pages[target][1], f"Broken anchor in {path}: {link}")
            checked += 1
    return checked


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pre-push", action="store_true", help="Check outgoing commits from Git hook input")
    if parser.parse_args().pre_push:
        check_push(sys.stdin)
    else:
        check_selection()
        print(f"Verified {len(FILES)} reading files and {check_links()} local links.")
