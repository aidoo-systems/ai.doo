"""The site is served on aidoo.biz and aidoo.im: a page calls the API by a relative path, so it works on whichever name it was opened on."""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {
    ".git",
    ".claude",
    "_docs_build",
    "docs",
    "overrides",
    "node_modules",
    "internal",
    "scripts",
    "tests",
}
ABSOLUTE_API = re.compile(r"https?://[\w.-]+/api/", re.IGNORECASE)


def _served_files():
    for pattern in ("*.html", "*.js"):
        for path in sorted(REPO_ROOT.rglob(pattern)):
            if not SKIP_DIRS.intersection(path.relative_to(REPO_ROOT).parts):
                yield path


def test_no_page_calls_the_api_by_a_full_address():
    offenders = [
        str(p.relative_to(REPO_ROOT))
        for p in _served_files()
        if ABSOLUTE_API.search(p.read_text(encoding="utf-8"))
    ]
    assert offenders == []


def test_the_chat_pages_still_call_the_chat():
    for page in ("index.html", "pika/index.html", "vera/index.html"):
        html = (REPO_ROOT / page).read_text(encoding="utf-8")
        assert 'fetch("/api/chat"' in html, page
