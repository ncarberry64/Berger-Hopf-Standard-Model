"""Read the working BHSM milestone and its linked research, entirely offline."""

from collections import Counter, deque
from functools import lru_cache
from math import fsum, log
from pathlib import Path
import re
from textwrap import wrap

_DOCS = Path(__file__).resolve().parents[2] / "docs"
_ROOTS = ("BHSM_CONTINUE.md", "BHSM_SYSTEM.md")
_LINK = re.compile(r"\[([^\]\n]*)\]\(([^)\n]+)\)")
_LOCAL = re.compile(r"(?:\./)?([A-Za-z0-9][A-Za-z0-9_.-]*\.md)(?:#[^\s]*)?")
_ARCHIVE = re.compile(r"_v\d|^legacy_|_full_corpus_|(?:^|_)(?:archive|private)[_.]", re.I)
_WORD = re.compile(r"[^\W_]+(?:\.\d+)*")
_STOP = set("""
a above about all an and any are as at be between both by can could did do does each
for from get has have how i if in into is it its me my of on or our out s should so
that the their them there these they this to us was we what when where which who why
will with would you your tell explain please give show find using
""".split())


def _words(text):
    return {w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w
            for w in _WORD.findall(text.casefold()) if w not in _STOP}


def _blocks(source):
    """Skip navigation and fenced commands. Keep each excerpt within one heading."""
    heading, text = "", ""
    for para in re.split(r"\n\s*\n|\n(?=#{1,6} )", source):
        if para.startswith(("[", "**[")) and " · [" in para and "\n" not in para:
            continue
        para = _LINK.sub(r"\1", para).replace("**", "").strip()
        if not para:
            continue
        if para.startswith("#"):
            if text:
                yield heading, text
                text = ""
            heading, _, para = para.lstrip("# ").partition("\n")
        para = " ".join(para.split())
        if not para:
            continue
        if len(text) + len(para) + 1 > 800:
            if text:
                yield heading, text
            pieces = wrap(para, width=800, break_on_hyphens=False)
            for piece in pieces[:-1]:
                yield heading, piece
            text = pieces[-1]
        else:
            text = (text + " " + para).strip()
    if text:
        yield heading, text


@lru_cache(maxsize=768)
def _read(path, mtime_ns, size):
    # The stat pair invalidates this document across edits in a running session.
    source = path.read_text(encoding="utf-8-sig")
    source = re.sub(r"(?ms)^~~~.*?^~~~[^\n]*|^`{3}.*?^`{3}[^\n]*", "", source)
    links = [m[1] for _, dest in _LINK.findall(source) if (m := _LOCAL.fullmatch(dest))]
    blocks = [(h or path.stem, text, _words(h), _words(text)) for h, text in _blocks(source)]
    return links, blocks


def _documents():
    # Only flat Markdown links within docs/ are eligible. A preference cannot add a file.
    if _DOCS.resolve() != _DOCS:
        return
    queue = deque(_ROOTS)
    seen = set()
    while queue:
        name = queue.popleft()
        if name in seen or _ARCHIVE.search(name):
            continue
        seen.add(name)
        path = _DOCS / name
        if path.is_symlink() or not path.is_file():
            continue
        stat = path.stat()
        links, blocks = _read(path, stat.st_mtime_ns, stat.st_size)
        queue.extend(links)
        yield name, blocks


def search(query: str, limit: int = 4, preferred: tuple[str, ...] = ()) -> list[dict]:
    """Rank matching passages, returning at most one passage per working document."""
    terms = _words(query)
    recent = terms & {"latest", "newest", "recent", "recently"}
    if recent:
        terms = terms - recent - {"result", "finding", "update"} or terms
    if len(terms) > 1:
        terms.discard("bhsm")
    if not terms or limit <= 0:
        return []
    matches, freq = [], Counter()
    count = 0
    for position, (name, blocks) in enumerate(_documents()):
        path = "docs/" + name
        # The continuation page places recent findings first, independent of checkout time.
        prior = 1 + (1.2 if recent else .3) / (1 + position / 12)
        if name in {"BHSM_CONTINUE.md", "BHSM_RESEARCH.md"}:
            prior = .93
        if terms == {"bhsm"} and name == "BHSM_SYSTEM.md":
            prior = 2.
        if name in preferred or path in preferred:
            prior *= 1.12
        for index, (heading, text, title, body) in enumerate(blocks):
            count += 1
            hits = terms & body
            if index == 0:
                title = title | (_words(name[:-3]) - {"bhsm"})
            if hits or terms <= title:
                freq.update(hits)
                author = "clarification" in body or "clarification" in title
                boost = 1.12 if author and not recent else 1
                matches.append((path, heading, text, hits, title & terms, prior * boost))

    weights = {w: 1 + log((1 + count) / (1 + freq[w])) for w in terms}

    def score(match):
        _, _, _, hits, title, prior = match
        body = fsum(weights[w] for w in hits | title)
        bonus = fsum(weights[w] for w in title & hits)
        return prior * (body + .24 * bonus) * len(hits | title)**.5

    results, paths, used = [], set(), set()
    for path, heading, text, *_ in sorted(matches, key=score, reverse=True):
        if path in paths or text in used:
            continue
        paths.add(path)
        used.add(text)
        results.append(dict(path=path, heading=heading, text=text))
        if len(results) == limit:
            break
    return results
