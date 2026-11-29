"""Tests for scripts/lint_wiki.py and live wiki structural invariants."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

from scripts import lint_wiki


def _write_page(path: Path, frontmatter: str, body: str = "Body text.\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{frontmatter.strip()}\n---\n\n{body}", encoding="utf-8")


def _setup_minimal_repo(tmp_path: Path) -> Path:
    (tmp_path / "raw" / "articles").mkdir(parents=True, exist_ok=True)
    (tmp_path / "raw" / "articles" / "a.md").write_text("# A\n", encoding="utf-8")
    (tmp_path / "raw" / "articles" / "b.md").write_text("# B\n", encoding="utf-8")
    for sub in ("guides", "concepts", "playbooks", "watchlist"):
        (tmp_path / "wiki" / sub).mkdir(parents=True, exist_ok=True)
    (tmp_path / "wiki" / "index.md").write_text("# Index\n", encoding="utf-8")
    return tmp_path


def test_lint_wiki_passes_valid_repo(tmp_path: Path) -> None:
    repo = _setup_minimal_repo(tmp_path)
    _write_page(
        repo / "wiki" / "concepts" / "sample.md",
        """
topic: Sample
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/a.md
  - raw/articles/b.md
""",
        body=(
            "See `raw/articles/a.md`, [Overview](../guides/overview.md), "
            "and [Other](../concepts/other.md).\n"
        ),
    )
    _write_page(
        repo / "wiki" / "concepts" / "other.md",
        """
topic: Other
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/b.md
""",
        body=(
            "See `raw/articles/b.md`, [Overview](../guides/overview.md), "
            "and [Sample](../concepts/sample.md).\n"
        ),
    )
    _write_page(
        repo / "wiki" / "guides" / "overview.md",
        """
topic: Overview
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/a.md
  - raw/articles/b.md
""",
        body="Covers [Sample](../concepts/sample.md) and [Other](../concepts/other.md).\n",
    )
    (repo / "wiki" / "index.md").write_text(
        "# Index\n"
        "- [Overview](guides/overview.md): guide\n"
        "- [Other](concepts/other.md): other\n"
        "- [Sample](concepts/sample.md): summary\n",
        encoding="utf-8",
    )
    assert lint_wiki.lint_wiki(repo, today=dt.date(2026, 11, 29)) == []


def test_lint_wiki_catches_structural_violations(tmp_path: Path) -> None:
    repo = _setup_minimal_repo(tmp_path)
    # High confidence with 1 source, broken inline citation, >260 lines, and orphan.
    long_body = "See `raw/articles/missing.md`.\n" + ("line\n" * 260)
    _write_page(
        repo / "wiki" / "concepts" / "bad.md",
        """
topic: Bad
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/a.md
""",
        body=long_body,
    )
    # Expired watchlist item (>60 days) and dead index link.
    _write_page(
        repo / "wiki" / "watchlist" / "old.md",
        """
topic: Old
confidence: low
last_verified: 2026-09-01
sources:
  - raw/articles/a.md
""",
    )
    (repo / "wiki" / "index.md").write_text(
        "# Index\n"
        "- [Old](watchlist/old.md): stale\n"
        "- [Dead](playbooks/ghost.md): missing\n",
        encoding="utf-8",
    )

    issues = lint_wiki.lint_wiki(repo, today=dt.date(2026, 11, 29))
    codes = {i.code for i in issues}
    assert "HIGH_CONFIDENCE_UNDER_SOURCED" in codes
    assert "BROKEN_RAW_CITATION" in codes
    assert "PAGE_TOO_LONG" in codes
    assert "ORPHAN_PAGE" in codes
    assert "DEAD_INDEX_LINK" in codes
    assert "TTL_EXPIRED" in codes


def test_lint_wiki_validates_guides_and_internal_links(tmp_path: Path) -> None:
    repo = _setup_minimal_repo(tmp_path)
    _write_page(
        repo / "wiki" / "concepts" / "sample.md",
        """
topic: Sample
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/a.md
  - raw/articles/b.md
""",
        body="See `raw/articles/a.md`.\n",
    )
    _write_page(
        repo / "wiki" / "guides" / "overview.md",
        """
topic: Overview Guide
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/a.md
  - raw/articles/b.md
""",
        body=(
            "Valid: [Sample](../concepts/sample.md) and [[concepts/sample]].\n"
            "Broken: [Ghost](../concepts/missing.md) and [[playbooks/missing]].\n"
        ),
    )
    (repo / "wiki" / "home.md").write_text(
        "---\ntitle: Home\n---\n\n"
        "See [Overview](guides/overview.md) and [Broken](guides/nope.md).\n",
        encoding="utf-8",
    )
    (repo / "wiki" / "index.md").write_text(
        "# Index\n"
        "- [Overview Guide](guides/overview.md): entry point\n"
        "- [Sample](concepts/sample.md): atomic concept\n",
        encoding="utf-8",
    )
    issues = lint_wiki.lint_wiki(repo, today=dt.date(2026, 11, 29))
    broken = [i for i in issues if i.code == "BROKEN_WIKI_LINK"]
    assert len(broken) == 3


def test_repo_wiki_passes_lint() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    issues = lint_wiki.lint_wiki(repo_root)
    assert issues == [], "\n".join(i.format() for i in issues)


def test_lint_wiki_rejects_duplicate_sources_for_high_confidence(tmp_path: Path) -> None:
    repo = _setup_minimal_repo(tmp_path)
    _write_page(
        repo / "wiki" / "concepts" / "dup.md",
        """
topic: Duplicate Sources
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/a.md
  - raw/articles/a.md
""",
        body="See `raw/articles/a.md`, [G](../guides/g.md), and [O](../concepts/other.md).\n",
    )
    _write_page(
        repo / "wiki" / "concepts" / "other.md",
        """
topic: Other
confidence: medium
last_verified: 2026-11-29
sources:
  - raw/articles/b.md
""",
        body="See `raw/articles/b.md`, [G](../guides/g.md), and [D](../concepts/dup.md).\n",
    )
    _write_page(
        repo / "wiki" / "guides" / "g.md",
        """
topic: Guide
confidence: high
last_verified: 2026-11-29
sources:
  - raw/articles/a.md
  - raw/articles/b.md
""",
        body="[Dup](../concepts/dup.md) and [Other](../concepts/other.md).\n",
    )
    (repo / "wiki" / "index.md").write_text(
        "# Index\n"
        "- [Guide](guides/g.md): g\n"
        "- [Dup](concepts/dup.md): d\n"
        "- [Other](concepts/other.md): o\n",
        encoding="utf-8",
    )
    issues = lint_wiki.lint_wiki(repo, today=dt.date(2026, 11, 29))
    codes = {i.code for i in issues}
    assert "DUPLICATE_SOURCE" in codes
    assert "HIGH_CONFIDENCE_UNDER_SOURCED" in codes


def test_agents_md_mirrors_stay_in_sync() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    agents = (repo_root / "AGENTS.md").read_text(encoding="utf-8")
    claude = (repo_root / "CLAUDE.md").read_text(encoding="utf-8")
    gemini = (repo_root / "GEMINI.md").read_text(encoding="utf-8")
    assert agents == claude
    assert agents == gemini
