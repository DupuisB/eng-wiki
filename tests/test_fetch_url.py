"""Unit tests for scripts/fetch_url.py."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import yaml

from scripts import fetch_sources, fetch_url


def _parse_frontmatter(md_text: str) -> tuple[dict, str]:
    assert md_text.startswith("---\n")
    _, fm_raw, body = md_text.split("---\n", 2)
    return yaml.safe_load(fm_raw), body.lstrip("\n")


def test_fetch_url_archives_article_with_frontmatter_and_state(
    tmp_path: Path, monkeypatch
) -> None:
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"
    url = "https://engineering.example.com/posts/cad-verification-loops"
    long_markdown = " ".join(["cad"] * 450)

    monkeypatch.setattr(
        fetch_url.trafilatura,
        "fetch_url",
        MagicMock(return_value="<html><body><article>CAD details</article></body></html>"),
    )
    monkeypatch.setattr(
        fetch_url.trafilatura,
        "extract",
        MagicMock(return_value=long_markdown),
    )
    monkeypatch.setattr(
        fetch_url.trafilatura,
        "extract_metadata",
        MagicMock(
            return_value=SimpleNamespace(
                title="Programmatic CAD Verification Loops",
                date="2026-11-15",
            )
        ),
    )

    counts = fetch_url.fetch_urls(
        urls=[url],
        state_path=state_path,
        output_dir=output_dir,
        tag="3d-design",
    )

    assert counts == {
        "written": 1,
        "skipped_existing": 0,
        "skipped_filter": 0,
        "skipped_unavailable": 0,
        "errors": 0,
    }

    expected_file = output_dir / "research" / "2026-11-15-programmatic-cad-verification-loops.md"
    assert expected_file.is_file()

    meta, body = _parse_frontmatter(expected_file.read_text(encoding="utf-8"))
    assert meta["title"] == "Programmatic CAD Verification Loops"
    assert meta["url"] == url
    assert meta["published_at"] == "2026-11-15"
    assert isinstance(meta["fetched_at"], str) and "T" in meta["fetched_at"]
    assert meta["tier"] == 1
    assert meta["research_tag"] == "3d-design"
    assert body.strip() == long_markdown

    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert url in state["processed"]
    assert state["processed"][url]["url"] == url
    assert state["processed"][url]["source"] == "research:3d-design"


def test_fetch_url_rejects_below_min_words_and_records_filter(
    tmp_path: Path, monkeypatch
) -> None:
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"
    url = "https://example.com/short-announcement"
    short_markdown = " ".join(["release"] * 50)

    monkeypatch.setattr(
        fetch_url.trafilatura,
        "fetch_url",
        MagicMock(return_value="<html><body><p>Short post</p></body></html>"),
    )
    monkeypatch.setattr(
        fetch_url.trafilatura,
        "extract",
        MagicMock(return_value=short_markdown),
    )
    monkeypatch.setattr(
        fetch_url.trafilatura,
        "extract_metadata",
        MagicMock(return_value=SimpleNamespace(title="Short Announcement", date="2026-11-20")),
    )

    counts = fetch_url.fetch_urls(
        urls=[url],
        state_path=state_path,
        output_dir=output_dir,
        tag="tools",
    )

    assert counts["written"] == 0
    assert counts["skipped_filter"] == 1
    assert not (output_dir / "research").exists()

    state = json.loads(state_path.read_text(encoding="utf-8"))
    entry = state["processed"][url]
    assert entry["status"] == "skipped_filter"
    assert entry["reason"].startswith("min_words:50<")


def test_fetch_url_skips_duplicate_url(tmp_path: Path, monkeypatch) -> None:
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"
    url = "https://example.com/already-archived"

    state = {"processed": {}}
    fetch_sources.mark_processed(
        state=state,
        item_id=url,
        url=url,
        title="Already Archived",
        source="research",
        path=output_dir / "research" / "2026-11-01-already-archived.md",
    )
    fetch_sources.save_state(state_path, state)

    fetch_mock = MagicMock()
    monkeypatch.setattr(fetch_url.trafilatura, "fetch_url", fetch_mock)

    counts = fetch_url.fetch_urls(
        urls=[url],
        state_path=state_path,
        output_dir=output_dir,
        tag="evals",
    )

    assert counts["skipped_existing"] == 1
    assert counts["written"] == 0
    fetch_mock.assert_not_called()


def test_fetch_url_archives_youtube_talk(tmp_path: Path, monkeypatch) -> None:
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"
    url = "https://www.youtube.com/watch?v=abc123def45"
    long_transcript = " ".join(["systems"] * 420)

    class FakeYDL:
        def __init__(self, opts: dict) -> None:
            self.opts = opts

        def __enter__(self) -> FakeYDL:
            return self

        def __exit__(self, exc_type, exc, tb) -> None:
            return None

        def extract_info(self, target_url: str, download: bool = False) -> dict:
            return {
                "title": "Deep Dive on Agent Sandboxing",
                "upload_date": "20261110",
            }

    monkeypatch.setattr(fetch_url.yt_dlp, "YoutubeDL", FakeYDL)
    monkeypatch.setattr(
        fetch_url,
        "fetch_youtube_transcript",
        MagicMock(return_value=long_transcript),
    )

    counts = fetch_url.fetch_urls(
        urls=[url],
        state_path=state_path,
        output_dir=output_dir,
        tag="sandboxing",
    )

    assert counts["written"] == 1
    expected_file = output_dir / "research" / "2026-11-10-deep-dive-on-agent-sandboxing.md"
    assert expected_file.is_file()

    meta, body = _parse_frontmatter(expected_file.read_text(encoding="utf-8"))
    assert meta["title"] == "Deep Dive on Agent Sandboxing"
    assert meta["published_at"] == "2026-11-10"
    assert meta["research_tag"] == "sandboxing"
    assert body.strip() == long_transcript


def test_fetch_url_rewrites_arxiv_pdf_to_html_and_falls_back_to_abs(
    tmp_path: Path, monkeypatch
) -> None:
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"
    pdf_url = "https://arxiv.org/pdf/2401.12345.pdf"
    requested_urls: list[str] = []
    long_body = " ".join(["verification"] * 420)

    def fake_fetch(target: str) -> str | None:
        requested_urls.append(target)
        if target == "https://arxiv.org/html/2401.12345":
            return None
        if target == "https://arxiv.org/abs/2401.12345":
            return "<html><body>abstract</body></html>"
        return None

    monkeypatch.setattr(fetch_url.trafilatura, "fetch_url", fake_fetch)
    monkeypatch.setattr(fetch_url.trafilatura, "extract", lambda html, **kw: long_body)
    monkeypatch.setattr(
        fetch_url.trafilatura,
        "extract_metadata",
        lambda html, **kw: SimpleNamespace(title="Paper Title", date="2024-01-22"),
    )

    counts = fetch_url.fetch_urls(
        urls=[pdf_url],
        state_path=state_path,
        output_dir=output_dir,
        tag="formal",
    )

    assert counts["written"] == 1
    assert requested_urls == [
        "https://arxiv.org/html/2401.12345",
        "https://arxiv.org/abs/2401.12345",
    ]
    assert (output_dir / "research" / "2024-01-22-paper-title.md").is_file()


def test_fetch_url_fixes_stale_arxiv_metadata_date_and_dedups_variants(
    tmp_path: Path, monkeypatch
) -> None:
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"
    html_url = "https://arxiv.org/html/2512.08296v1"
    abs_url = "https://arxiv.org/abs/2512.08296"
    long_body = " ".join(["scaling"] * 420)

    monkeypatch.setattr(
        fetch_url.trafilatura, "fetch_url", MagicMock(return_value="<html>ok</html>")
    )
    monkeypatch.setattr(fetch_url.trafilatura, "extract", lambda html, **kw: long_body)
    monkeypatch.setattr(
        fetch_url.trafilatura,
        "extract_metadata",
        lambda html, **kw: SimpleNamespace(title="Scaling Agents", date="2023-06-23"),
    )

    first = fetch_url.fetch_urls(
        urls=[html_url],
        state_path=state_path,
        output_dir=output_dir,
        tag="orchestration",
    )
    assert first["written"] == 1
    expected = output_dir / "research" / "2025-12-01-scaling-agents.md"
    assert expected.is_file()
    meta, _ = _parse_frontmatter(expected.read_text(encoding="utf-8"))
    assert meta["published_at"] == "2025-12-01"

    second = fetch_url.fetch_urls(
        urls=[abs_url],
        state_path=state_path,
        output_dir=output_dir,
        tag="orchestration-2",
    )
    assert second["skipped_existing"] == 1
    assert second["written"] == 0
