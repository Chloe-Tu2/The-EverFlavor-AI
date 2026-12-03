"""Link accuracy (scripts/knowledge/link_check.py): only 404 and 410 count as a page gone; a site refusing an
automated check (403, 429) is not judged; Wikipedia titles are read from our links as Wikipedia writes them."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "knowledge"))

import link_check as lc


def test_only_404_and_410_mean_gone() -> None:
    assert lc.kind("dead (404)") == lc.kind("dead (410)") == "gone (404, 410)"
    assert lc.kind("dead (403)") == lc.kind("dead (429)") == "refused the check (403, 429)"
    assert lc.kind("dead (502)") == lc.kind("unreachable") == "error or unreachable"
    assert lc.kind("ok") == "ok" and lc.kind("redirected away") == "redirected away"


def test_wikipedia_titles_from_our_links() -> None:
    assert lc.wiki_title("https://en.wikipedia.org/wiki/Gosh-e_fil") == "Gosh-e fil"
    assert lc.wiki_title("https://en.wikipedia.org/wiki/Jerusalem_ka%27ak") == "Jerusalem ka'ak"


def test_only_http_links_are_requested() -> None:
    assert lc.get("file:///etc/passwd") == (0, "not an http(s) link")
