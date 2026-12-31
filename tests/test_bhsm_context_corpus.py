"""Checks for the BHSM research partner's working research excerpts."""
from pathlib import Path

import pytest

from research.bhsm_context import corpus


@pytest.fixture
def docs(tmp_path, monkeypatch):
    root = tmp_path / "docs"
    root.mkdir()
    monkeypatch.setattr(corpus, "_DOCS", root.resolve())

    def write(name, text):
        (root / name).write_text(text, encoding="utf-8")

    return write


def test_milestone_and_author_context(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert corpus.search("What is BHSM?", 1)[0]["path"] == "docs/BHSM_SYSTEM.md"
    results = corpus.search("electron positron handedness charge")
    assert any(row["path"] == "docs/BHSM_HANDEDNESS.md" and "handedness" in row["text"]
               for row in results)
    assert 1 <= len(results) <= 4
    assert len({row["path"] for row in results}) == len(results)
    for row in results:
        assert set(row) == {"path", "heading", "text"}
        assert row["heading"] and 0 < len(row["text"]) <= 800
        assert (Path(corpus.__file__).resolve().parents[2] / row["path"]).is_file()


def test_follow_links_and_refresh_edits(docs):
    docs("BHSM_CONTINUE.md", "# Next\n\n[Current work](./today.md#status)")
    docs("today.md", "# Status\n\n[Details](result.md)")
    docs("result.md", "# Model\n\n[Root](BHSM_CONTINUE.md)\n\n## Limits\n" +
         "bounded " * 200 + "spatially resolved flux")
    rows = corpus.search("spatially resolved flux")
    assert len(rows) == 1 and rows[0]["heading"] == "Limits"
    assert rows[0]["path"] == "docs/result.md"
    assert len(rows[0]["text"]) <= 800 and "spatially resolved flux" in rows[0]["text"]
    docs("result.md", "# Model\n\nFlux withdrawn.")
    assert corpus.search("spatially") == []
    assert corpus.search("withdrawn")[0]["text"] == "Flux withdrawn."
    docs("today.md", "# Status\n\nChanged subject.")
    assert corpus.search("withdrawn") == []


def test_not_an_archive_or_filesystem_search(docs, tmp_path):
    docs("BHSM_SYSTEM.md", """# Overview

[Older](paper_V11_1.md) [External](https://example.org/other.md)
[Elsewhere](../external.md) [Private](private_notes.md) [Link](alias.md)

~~~
[In example](other.md)
~~~
""")
    for name in ("paper_V11_1.md", "other.md", "private_notes.md", "../external.md"):
        docs(name, "# Forbidden\n\nUnpublished material.")
    try:
        (tmp_path / "docs" / "alias.md").symlink_to(tmp_path / "external.md")
    except OSError:
        pass  # Some Windows accounts cannot create symlinks.
    assert corpus.search("unpublished", preferred=("docs/other.md", "../external.md")) == []


def test_boost_only_matching_material(docs):
    docs("BHSM_CONTINUE.md", "[New](new.md) [Old](old.md) [Different](different.md)")
    docs("new.md", "# Updated\n\nAngular pressure measured.")
    docs("old.md", "# Prior\n\nAngular pressure estimate.")
    docs("different.md", "# Other\n\nGalaxies.")
    assert corpus.search("latest angular pressure", 1)[0]["path"] == "docs/new.md"
    assert corpus.search("angular pressure", 1, ("old.md",))[0]["path"] == "docs/old.md"
    assert len(corpus.search("angular pressure", preferred=("docs/different.md",))) == 2
    assert corpus.search("unmatched", preferred=("docs/new.md",)) == []
    assert corpus.search("angular", 0) == corpus.search("   ") == []


def test_portable_reading():
    from scripts.bhsm_context import packet, questions, READING
    rows = list(questions())
    assert len(rows) == len({r["topic"] for r in rows}) == len({r["question"] for r in rows}) >= 40
    assert {"core", "one_skin", "forward_time", "muon_response", "completion"} <= {r["topic"] for r in rows}
    data = packet("test")
    assert all("Source file · docs/"+name+".md" in data for name in READING)
    assert all(row["question"] in data and row["answer"] in data for row in rows)
    assert "C:" + chr(92) + "Users" not in data and "C:/Users" not in data
    assert "0.00018437" in data and "0.0131%" in data
    assert "observer" in data and "Operation Muon" in data
