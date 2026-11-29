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
    assert len(sources) == 11
    expected_names = {
        "AI Engineer",
        "Anthropic Engineering",
        "Cloudflare Blog",
        "Datadog Engineering",
        "Drew Breunig",
        "Eugene Yan",
        "Fly.io Blog",
        "Hamel Husain",
        "Jepsen",
        "Marc Brooker",
        "Simon Willison",
    }
    assert names == expected_names
    yt_sources = [s for s in sources if s["type"] == "youtube_channel"]
    assert len(yt_sources) == 1
    assert yt_sources[0]["channel_id"] == "UCLKPca3kwwd-B59HNr-_lvA"
    assert yt_sources[0]["handle"] == "@aiDotEngineer"
    by_name = {s["name"]: s for s in sources}
    assert by_name["Simon Willison"]["exclude_patterns"]
    assert by_name["Jepsen"]["exclude_patterns"]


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

    long_markdown = " ".join(["queue"] * 420)
    monkeypatch.setattr(fetch_sources.feedparser, "parse", lambda url: fake_feed)
    fetch_url_mock = MagicMock(return_value="<html><body><p>Queue details.</p></body></html>")
    extract_mock = MagicMock(return_value=long_markdown)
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
        "skipped_filter": 0,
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
    assert body.strip() == long_markdown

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
        "skipped_filter": 0,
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
        "skipped_filter": 0,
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


def test_run_ingest_filters_by_min_words_and_records_state(tmp_path: Path, monkeypatch) -> None:
    sources_path = _write_sources(
        tmp_path / "sources.yaml",
        [
            {
                "name": "Example Blog",
                "type": "rss",
                "url": "https://example.com/rss.xml",
                "tier": 1,
                "min_words": 10,
            }
        ],
    )
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"

    fake_feed = SimpleNamespace(
        entries=[
            {
                "id": "short-1",
                "title": "Too Short Post",
                "link": "https://example.com/short",
                "published_parsed": time.strptime("2026-11-01", "%Y-%m-%d"),
            },
            {
                "id": "long-1",
                "title": "Deep Dive Post",
                "link": "https://example.com/deep-dive",
                "published_parsed": time.strptime("2026-11-02", "%Y-%m-%d"),
            },
        ]
    )
    monkeypatch.setattr(fetch_sources.feedparser, "parse", lambda url: fake_feed)
    fetch_url_mock = MagicMock(return_value="<html></html>")
    extract_mock = MagicMock(
        side_effect=[
            "Just five words here total.",
            "This article has more than ten words so it should pass the filter cleanly.",
        ]
    )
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
        "skipped_filter": 1,
        "skipped_unavailable": 0,
        "errors": 0,
    }
    assert not (output_dir / "articles" / "2026-11-01-too-short-post.md").exists()
    assert (output_dir / "articles" / "2026-11-02-deep-dive-post.md").exists()

    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["processed"]["short-1"]["status"] == "skipped_filter"
    assert state["processed"]["short-1"]["url"] == "https://example.com/short"

    # Second run skips both without re-fetching
    second = fetch_sources.run_ingest(
        sources_path=sources_path,
        state_path=state_path,
        output_dir=output_dir,
        delay_range=(0.0, 0.0),
    )
    assert second == {
        "written": 0,
        "skipped_existing": 2,
        "skipped_filter": 0,
        "skipped_unavailable": 0,
        "errors": 0,
    }
    assert fetch_url_mock.call_count == 2


def test_run_ingest_filters_by_include_and_exclude_patterns(tmp_path: Path, monkeypatch) -> None:
    sources_path = _write_sources(
        tmp_path / "sources.yaml",
        [
            {
                "name": "Filtered Blog",
                "type": "rss",
                "url": "https://example.com/rss.xml",
                "tier": 1,
                "min_words": 0,
                "include_patterns": [r"(?i)eval|consensus", r"/deep/"],
                "exclude_patterns": [r"(?i)weeknotes", r"release-\d+"],
            }
        ],
    )
    state_path = tmp_path / "state.json"
    output_dir = tmp_path / "raw"

    fake_feed = SimpleNamespace(
        entries=[
            {
                "id": "keep-title",
                "title": "Production Eval Pipelines",
                "link": "https://example.com/prod-evals",
                "published_parsed": time.strptime("2026-11-01", "%Y-%m-%d"),
            },
            {
                "id": "keep-url",
                "title": "Raft Notes",
                "link": "https://example.com/deep/raft",
                "published_parsed": time.strptime("2026-11-02", "%Y-%m-%d"),
            },
            {
                "id": "drop-include",
                "title": "Random Thoughts",
                "link": "https://example.com/random",
                "published_parsed": time.strptime("2026-11-03", "%Y-%m-%d"),
            },
            {
                "id": "drop-exclude-title",
                "title": "Weeknotes on Eval Tooling",
                "link": "https://example.com/weeknotes",
                "published_parsed": time.strptime("2026-11-04", "%Y-%m-%d"),
            },
            {
                "id": "drop-exclude-url",
                "title": "Consensus Engine",
                "link": "https://example.com/release-12",
                "published_parsed": time.strptime("2026-11-05", "%Y-%m-%d"),
            },
        ]
    )
    monkeypatch.setattr(fetch_sources.feedparser, "parse", lambda url: fake_feed)
    fetch_url_mock = MagicMock(return_value="<html></html>")
    extract_mock = MagicMock(return_value="Valid body.")
    monkeypatch.setattr(fetch_sources.trafilatura, "fetch_url", fetch_url_mock)
    monkeypatch.setattr(fetch_sources.trafilatura, "extract", extract_mock)

    counts = fetch_sources.run_ingest(
        sources_path=sources_path,
        state_path=state_path,
        output_dir=output_dir,
        delay_range=(0.0, 0.0),
    )
    assert counts == {
        "written": 2,
        "skipped_existing": 0,
        "skipped_filter": 3,
        "skipped_unavailable": 0,
        "errors": 0,
    }
    assert fetch_url_mock.call_count == 2

    state = json.loads(state_path.read_text(encoding="utf-8"))
    for filtered_id in ("drop-include", "drop-exclude-title", "drop-exclude-url"):
        assert state["processed"][filtered_id]["status"] == "skipped_filter"

    # Re-running does not re-fetch filtered or written items
    second = fetch_sources.run_ingest(
        sources_path=sources_path,
        state_path=state_path,
        output_dir=output_dir,
        delay_range=(0.0, 0.0),
    )
    assert second == {
        "written": 0,
        "skipped_existing": 5,
        "skipped_filter": 0,
        "skipped_unavailable": 0,
        "errors": 0,
    }
    assert fetch_url_mock.call_count == 2


def test_write_raw_document_never_overwrites_existing_files(tmp_path: Path) -> None:
    first = fetch_sources.write_raw_document(
        output_dir=tmp_path,
        subdir="articles",
        published="2026-11-29",
        title="Same Title",
        url="https://example.com/1",
        source_name="Test",
        tier=1,
        body="First body",
        item_id="same-id",
    )
    second = fetch_sources.write_raw_document(
        output_dir=tmp_path,
        subdir="articles",
        published="2026-11-29",
        title="Same Title",
        url="https://example.com/2",
        source_name="Test",
        tier=1,
        body="Second body",
        item_id="same-id",
    )
    third = fetch_sources.write_raw_document(
        output_dir=tmp_path,
        subdir="articles",
        published="2026-11-29",
        title="Same Title",
        url="https://example.com/3",
        source_name="Test",
        tier=1,
        body="Third body",
        item_id="same-id",
    )

    assert len({first, second, third}) == 3
    assert "First body" in first.read_text(encoding="utf-8")
    assert "Second body" in second.read_text(encoding="utf-8")
    assert "Third body" in third.read_text(encoding="utf-8")


def test_extract_youtube_video_id_rejects_non_youtube_hosts() -> None:
    assert (
        fetch_sources.extract_youtube_video_id({"link": "https://example.com/live/stream"})
        is None
    )
    assert (
        fetch_sources.extract_youtube_video_id({"link": "https://example.com/watch?v=abc123def45"})
        is None
    )
    assert (
        fetch_sources.extract_youtube_video_id({"link": "https://m.youtube.com/watch?v=abc123def45"})
        == "abc123def45"
    )
    assert (
        fetch_sources.extract_youtube_video_id({"link": "https://youtu.be/abc123def45"})
        == "abc123def45"
    )
    assert (
        fetch_sources.extract_youtube_video_id({"link": "https://www.youtube.com/live/xyz987"})
        == "xyz987"
    )
