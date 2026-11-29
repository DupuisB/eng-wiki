"""Unit tests for scripts/fetch_sources.py."""

from __future__ import annotations

import json
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import yaml
from youtube_transcript_api._errors import TranscriptsDisabled

from scripts import fetch_sources


def _write_sources(path: Path, sources: list[dict]) -> Path:
    path.write_text(yaml.safe_dump({"sources": sources}), encoding="utf-8")
    return path


def _parse_frontmatter(md_text: str) -> tuple[dict, str]:
    assert md_text.startswith("---\n")
    _, fm_raw, body = md_text.split("---\n", 2)
    return yaml.safe_load(fm_raw), body.lstrip("\n")


def test_seeded_sources_yaml_is_valid() -> None:
    sources_path = Path(__file__).resolve().parent.parent / "sources.yaml"
    sources = fetch_sources.load_sources(sources_path)
    names = {s["name"] for s in sources}
    assert len(sources) == 5
    assert "AI Engineer" in names
    assert "Anthropic Engineering" in names
    assert "Cloudflare Blog" in names
    assert "Datadog Engineering" in names
    assert "Simon Willison" in names
    yt_sources = [s for s in sources if s["type"] == "youtube_channel"]
    assert len(yt_sources) == 1
    assert yt_sources[0]["channel_id"] == "UCLKPca3kwwd-B59HNr-_lvA"
    assert yt_sources[0]["handle"] == "@aiDotEngineer"


def test_format_frontmatter_handles_special_chars() -> None:
    fm_block = fetch_sources.format_frontmatter(
        title="Agents: Why 'Eval-Driven' Loops Matter",
        url="https://example.com/post",
        published="2026-11-20",
        source="Anthropic Engineering",
        tier=1,
    )
    meta, _ = _parse_frontmatter(fm_block + "Body")
    assert meta == {
        "title": "Agents: Why 'Eval-Driven' Loops Matter",
        "url": "https://example.com/post",
        "published": "2026-11-20",
        "source": "Anthropic Engineering",
        "tier": 1,
    }


def test_merge_transcript_snippets_forms_paragraphs() -> None:
    snippets = [
        SimpleNamespace(text="Hello everyone,", start=0.0, duration=1.5),
        SimpleNamespace(text="today we talk about", start=1.5, duration=1.5),
        SimpleNamespace(text="agentic systems.", start=3.0, duration=1.5),
        SimpleNamespace(text="After a long pause,", start=10.0, duration=1.5),
        SimpleNamespace(text="we move to evals.", start=11.5, duration=1.5),
    ]
    merged = fetch_sources.merge_transcript_snippets(snippets, max_chars=200, pause_threshold=3.0)
    assert merged == (
        "Hello everyone, today we talk about agentic systems.\n\n"
        "After a long pause, we move to evals."
    )


def test_run_ingest_deduplicates_via_state_json(tmp_path: Path, monkeypatch) -> None:
    sources_path = _write_sources(
        tmp_path / "sources.yaml",
        [
            {
                "name": "Example Blog",
                "type": "rss",
                "url": "https://example.com/rss.xml",
                "tier": 2,
            }
        ],
    )
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"

    fake_feed = SimpleNamespace(
        entries=[
            {
                "id": "post-1",
                "title": "Scaling Distributed Queues",
                "link": "https://example.com/scaling-queues",
                "published_parsed": time.strptime("2026-11-01", "%Y-%m-%d"),
            }
        ]
    )

    monkeypatch.setattr(fetch_sources.feedparser, "parse", lambda url: fake_feed)
    fetch_url_mock = MagicMock(return_value="<html><body><p>Queue details.</p></body></html>")
    extract_mock = MagicMock(return_value="Queue details in Markdown.")
    monkeypatch.setattr(fetch_sources.trafilatura, "fetch_url", fetch_url_mock)
    monkeypatch.setattr(fetch_sources.trafilatura, "extract", extract_mock)

    first = fetch_sources.run_ingest(
        sources_path=sources_path,
        state_path=state_path,
        output_dir=output_dir,
        delay_range=(0.0, 0.0),
    )
    assert first == {
        "written": 1,
        "skipped_existing": 0,
        "skipped_unavailable": 0,
        "errors": 0,
    }

    written_file = output_dir / "articles" / "2026-11-01-scaling-distributed-queues.md"
    assert written_file.exists()
    meta, body = _parse_frontmatter(written_file.read_text(encoding="utf-8"))
    assert meta == {
        "title": "Scaling Distributed Queues",
        "url": "https://example.com/scaling-queues",
        "published": "2026-11-01",
        "source": "Example Blog",
        "tier": 2,
    }
    assert body.strip() == "Queue details in Markdown."

    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "post-1" in state["processed"]

    # Second run should skip without calling trafilatura again
    second = fetch_sources.run_ingest(
        sources_path=sources_path,
        state_path=state_path,
        output_dir=output_dir,
        delay_range=(0.0, 0.0),
    )
    assert second == {
        "written": 0,
        "skipped_existing": 1,
        "skipped_unavailable": 0,
        "errors": 0,
    }
    assert fetch_url_mock.call_count == 1


def test_run_ingest_handles_missing_youtube_transcript_gracefully(
    tmp_path: Path, monkeypatch
) -> None:
    sources_path = _write_sources(
        tmp_path / "sources.yaml",
        [
            {
                "name": "AI Engineer",
                "type": "youtube_channel",
                "channel_id": "UCLKPca3kwwd-B59HNr-_lvA",
                "tier": 1,
            }
        ],
    )
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"

    fake_feed = SimpleNamespace(
        entries=[
            {
                "yt_videoid": "no_caps_123",
                "title": "Talk Without Captions",
                "link": "https://www.youtube.com/watch?v=no_caps_123",
                "published_parsed": time.strptime("2026-11-10", "%Y-%m-%d"),
            },
            {
                "yt_videoid": "has_caps456",
                "title": "Talk With Captions",
                "link": "https://www.youtube.com/watch?v=has_caps456",
                "published_parsed": time.strptime("2026-11-11", "%Y-%m-%d"),
            },
        ]
    )
    monkeypatch.setattr(fetch_sources.feedparser, "parse", lambda url: fake_feed)

    class FakeYTApi:
        def fetch(self, video_id: str, languages: tuple[str, ...] | list[str] = ("en",)):
            if video_id == "no_caps_123":
                raise TranscriptsDisabled(video_id)
            return [
                SimpleNamespace(text="Welcome to the talk.", start=0.0, duration=2.0),
                SimpleNamespace(text="Here is the key insight.", start=2.0, duration=2.0),
            ]

    monkeypatch.setattr(fetch_sources, "YouTubeTranscriptApi", FakeYTApi)

    counts = fetch_sources.run_ingest(
        sources_path=sources_path,
        state_path=state_path,
        output_dir=output_dir,
        delay_range=(0.0, 0.0),
    )
    assert counts == {
        "written": 1,
        "skipped_existing": 0,
        "skipped_unavailable": 1,
        "errors": 0,
    }

    missing_file = output_dir / "talks" / "2026-11-10-talk-without-captions.md"
    present_file = output_dir / "talks" / "2026-11-11-talk-with-captions.md"
    assert not missing_file.exists()
    assert present_file.exists()
    meta, body = _parse_frontmatter(present_file.read_text(encoding="utf-8"))
    assert meta["source"] == "AI Engineer"
    assert meta["tier"] == 1
    assert "Welcome to the talk. Here is the key insight." in body


def test_backfill_uses_yt_dlp_flat_extraction(tmp_path: Path, monkeypatch) -> None:
    sources_path = _write_sources(
        tmp_path / "sources.yaml",
        [
            {
                "name": "AI Engineer",
                "type": "youtube_channel",
                "channel_id": "UCLKPca3kwwd-B59HNr-_lvA",
                "tier": 1,
            }
        ],
    )
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"

    captured_opts: dict = {}

    class FakeYoutubeDL:
        def __init__(self, opts: dict) -> None:
            captured_opts.update(opts)

        def __enter__(self) -> FakeYoutubeDL:
            return self

        def __exit__(self, *args: object) -> None:
            return None

        def extract_info(self, url: str, download: bool = False) -> dict:
            assert download is False
            assert "UCLKPca3kwwd-B59HNr-_lvA" in url
            return {
                "entries": [
                    {
                        "id": "backfill001",
                        "title": "Backfilled Keynote",
                        "upload_date": "20250501",
                    }
                ]
            }

    class FakeYTApi:
        def fetch(self, video_id: str, languages: tuple[str, ...] | list[str] = ("en",)):
            return [SimpleNamespace(text="Backfilled transcript.", start=0.0, duration=1.5)]

    monkeypatch.setattr(fetch_sources.yt_dlp, "YoutubeDL", FakeYoutubeDL)
    monkeypatch.setattr(fetch_sources, "YouTubeTranscriptApi", FakeYTApi)

    counts = fetch_sources.run_ingest(
        sources_path=sources_path,
        state_path=state_path,
        output_dir=output_dir,
        backfill=True,
        delay_range=(0.0, 0.0),
    )
    assert captured_opts["extract_flat"] is True
    assert captured_opts["skip_download"] is True
    assert counts["written"] == 1
    assert (output_dir / "talks" / "2025-05-01-backfilled-keynote.md").exists()
