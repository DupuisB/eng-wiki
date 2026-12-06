"""Deterministic single-URL archiver into raw/research/."""

from __future__ import annotations

import argparse
import logging
import re
import sys
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import trafilatura
import yaml
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.fetch_sources import (  # noqa: E402
    DEFAULT_RSS_MIN_WORDS,
    FetchLedger,
    extract_youtube_video_id,
    fetch_youtube_transcript,
    parse_published_date,
    write_exclusive_markdown,
)

logger = logging.getLogger(__name__)


def _normalize_date(raw_date: str | None) -> str:
    """Normalize a metadata date string to YYYY-MM-DD, defaulting to today's UTC date."""
    if isinstance(raw_date, str):
        match = re.search(r"\d{4}-\d{2}-\d{2}", raw_date.strip())
        if match:
            return match.group(0)
    return datetime.now(UTC).strftime("%Y-%m-%d")


def _fallback_title_from_url(url: str) -> str:
    """Derive a readable fallback title from a URL when metadata has no title."""
    parsed = urlparse(url)
    tail = parsed.path.rstrip("/").split("/")[-1]
    if tail:
        return tail.replace("-", " ").replace("_", " ").strip() or parsed.netloc or "Untitled"
    return parsed.netloc or "Untitled"


def format_research_frontmatter(
    title: str,
    url: str,
    published_at: str,
    fetched_at: str,
    tier: int,
    research_tag: str | None,
) -> str:
    """Render YAML frontmatter block for a raw/research/ Markdown document."""
    metadata: dict[str, Any] = {
        "title": title,
        "url": url,
        "published_at": published_at,
        "fetched_at": fetched_at,
        "tier": tier,
        "research_tag": research_tag,
    }
    dumped = yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True, default_flow_style=False)
    return f"---\n{dumped.strip()}\n---\n\n"


def _arxiv_id_date(url: str) -> str | None:
    """Infer YYYY-MM-01 submission month from modern arXiv URLs (YYMM.NNNNN)."""
    parsed = urlparse(url)
    host = parsed.netloc.lower().split(":")[0]
    if host not in ("arxiv.org", "www.arxiv.org"):
        return None
    match = re.search(r"/(?:abs|html|pdf)/(\d{2})(\d{2})\.\d+", parsed.path)
    if not match:
        return None
    yy, mm = int(match.group(1)), int(match.group(2))
    if not 1 <= mm <= 12:
        return None
    return f"20{yy:02d}-{mm:02d}-01"


def _rewrite_arxiv_candidates(url: str) -> list[str]:
    """Return ordered candidate URLs for arXiv PDF links (html first, then abs)."""
    parsed = urlparse(url)
    host = parsed.netloc.lower().split(":")[0]
    if host in ("arxiv.org", "www.arxiv.org") and parsed.path.startswith("/pdf/"):
        paper_id = parsed.path.removeprefix("/pdf/").strip("/")
        if paper_id.endswith(".pdf"):
            paper_id = paper_id[:-4]
        if paper_id:
            return [
                f"https://arxiv.org/html/{paper_id}",
                f"https://arxiv.org/abs/{paper_id}",
            ]
    return [url]


def fetch_article_with_metadata(url: str) -> tuple[str, str, str] | None:
    """Download an article/paper URL and return (title, published_at, markdown_body)."""
    for candidate_url in _rewrite_arxiv_candidates(url):
        downloaded = trafilatura.fetch_url(candidate_url)
        if not downloaded:
            logger.warning("Failed to download URL: %s", candidate_url)
            continue

        extracted = trafilatura.extract(
            downloaded,
            output_format="markdown",
            include_links=True,
        )
        if not extracted or not extracted.strip():
            logger.warning("Failed to extract Markdown from URL: %s", candidate_url)
            continue

        meta = trafilatura.extract_metadata(downloaded, default_url=candidate_url)
        raw_title = getattr(meta, "title", None) if meta is not None else None
        raw_date = getattr(meta, "date", None) if meta is not None else None

        title = (
            str(raw_title).strip()
            if raw_title and str(raw_title).strip()
            else _fallback_title_from_url(url)
        )
        published_at = _normalize_date(str(raw_date) if raw_date else None)
        arxiv_floor = _arxiv_id_date(candidate_url)
        if arxiv_floor is not None and (not raw_date or published_at[:7] < arxiv_floor[:7]):
            published_at = arxiv_floor
        return title, published_at, extracted.strip()

    return None


def fetch_youtube_with_metadata(
    url: str,
    video_id: str,
    yt_api: YouTubeTranscriptApi | None = None,
) -> tuple[str, str, str] | None:
    """Fetch YouTube metadata via yt-dlp and transcript via YouTubeTranscriptApi."""
    ydl_opts = {
        "skip_download": True,
        "ignoreerrors": True,
        "quiet": True,
    }
    info: dict[str, Any] = {}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        extracted_info = ydl.extract_info(url, download=False)
        if isinstance(extracted_info, dict):
            info = extracted_info

    body = fetch_youtube_transcript(video_id, api=yt_api)
    if body is None:
        return None

    raw_title = info.get("title")
    title = (
        str(raw_title).strip()
        if raw_title and str(raw_title).strip()
        else f"YouTube Talk {video_id}"
    )
    published_at = parse_published_date(info)
    return title, published_at, body


def write_research_document(
    output_dir: Path,
    published_at: str,
    fetched_at: str,
    title: str,
    url: str,
    tier: int,
    research_tag: str | None,
    body: str,
    item_id: str,
) -> Path:
    """Write a raw/research/<YYYY-MM-DD>-<slug>.md file without overwriting existing files."""
    frontmatter = format_research_frontmatter(
        title=title,
        url=url,
        published_at=published_at,
        fetched_at=fetched_at,
        tier=tier,
        research_tag=research_tag,
    )
    return write_exclusive_markdown(
        target_dir=output_dir / "research",
        date_prefix=published_at,
        title=title,
        item_id=item_id,
        content=f"{frontmatter}{body.rstrip()}\n",
    )


def fetch_urls(
    urls: list[str],
    state_path: Path,
    output_dir: Path,
    tag: str | None = None,
    tier: int = 1,
    min_words: int = DEFAULT_RSS_MIN_WORDS,
) -> dict[str, int]:
    """Fetch one or more URLs into raw/research/ and record them in state.json."""
    ledger = FetchLedger(state_path, output_dir)
    counts = {
        "written": 0,
        "skipped_existing": 0,
        "skipped_filter": 0,
        "skipped_unavailable": 0,
        "errors": 0,
    }
    yt_api = YouTubeTranscriptApi()
    source_label = f"research:{tag}" if tag else "research"

    for raw_url in urls:
        url = raw_url.strip()
        if not url:
            continue

        video_id = extract_youtube_video_id({"link": url})
        item_id = f"youtube:{video_id}" if video_id else url

        if ledger.contains(item_id, url):
            logger.info("Skipping already recorded URL: %s", url)
            counts["skipped_existing"] += 1
            continue

        try:
            if video_id:
                result = fetch_youtube_with_metadata(url, video_id, yt_api=yt_api)
            else:
                result = fetch_article_with_metadata(url)
        except Exception as exc:  # noqa: BLE001
            logger.error("Error fetching %s: %s", url, exc)
            counts["errors"] += 1
            continue

        if result is None:
            counts["skipped_unavailable"] += 1
            continue

        title, published_at, body = result
        word_count = len(body.split())
        if min_words > 0 and word_count < min_words:
            logger.info(
                "Filtered (min_words=%d < %d): %s (%s)",
                word_count,
                min_words,
                title,
                url,
            )
            outcome = ledger.record_result(
                item_id,
                url,
                title,
                source_label,
                filter_reason=f"min_words:{word_count}<{min_words}",
            )
            counts[outcome] += 1
            continue

        fetched_at = datetime.now(UTC).isoformat()
        write_archive = partial(
            write_research_document,
            output_dir=output_dir,
            published_at=published_at,
            fetched_at=fetched_at,
            title=title,
            url=url,
            tier=tier,
            research_tag=tag,
            body=body,
            item_id=item_id,
        )
        outcome = ledger.record_result(
            item_id, url, title, source_label, write_archive=write_archive
        )
        counts[outcome] += 1

    return counts


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Archive one or more primary source URLs into raw/research/."
    )
    parser.add_argument(
        "urls",
        nargs="+",
        help="One or more article, paper, or YouTube URLs to archive.",
    )
    parser.add_argument(
        "--tag",
        type=str,
        default=None,
        help="Optional research topic tag recorded in frontmatter (research_tag).",
    )
    parser.add_argument(
        "--tier",
        type=int,
        choices=(1, 2),
        default=1,
        help="Source tier recorded in frontmatter (default: 1).",
    )
    parser.add_argument(
        "--min-words",
        type=int,
        default=DEFAULT_RSS_MIN_WORDS,
        help=f"Minimum word count threshold (default: {DEFAULT_RSS_MIN_WORDS}).",
    )
    parser.add_argument(
        "--state",
        type=Path,
        default=Path("state.json"),
        help="Path to state.json (default: state.json).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("raw"),
        help="Root output directory (default: raw).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(message)s",
    )
    args = build_parser().parse_args(argv)
    counts = fetch_urls(
        urls=args.urls,
        state_path=args.state,
        output_dir=args.output_dir,
        tag=args.tag,
        tier=args.tier,
        min_words=args.min_words,
    )
    logger.info(
        "Done: written=%d skipped_existing=%d skipped_filter=%d skipped_unavailable=%d errors=%d",
        counts["written"],
        counts["skipped_existing"],
        counts["skipped_filter"],
        counts["skipped_unavailable"],
        counts["errors"],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
