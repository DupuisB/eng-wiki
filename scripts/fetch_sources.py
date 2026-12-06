"""Ingest engineering talks and articles from sources.yaml into raw/."""

from __future__ import annotations

import argparse
import hashlib
import logging
import os
import random
import re
import sys
import time
import unicodedata
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urljoin, urlparse

import feedparser
import trafilatura
import yaml
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import YouTubeTranscriptApiException

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.lint_wiki import read_frontmatter  # noqa: E402
from scripts.wiki_ledger import (  # noqa: E402
    load_state,
    save_state,
    staged_text,
    state_lock,
    sync_directory,
)

logger = logging.getLogger(__name__)

YOUTUBE_ATOM_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
DEFAULT_DELAY_RANGE = (1.5, 4.0)
DEFAULT_RSS_MIN_WORDS = 400


def slugify(text: str, max_length: int = 80) -> str:
    """Convert text into a filesystem-safe lowercase ASCII slug."""
    normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", normalized.lower()).strip("-")
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip("-")
    return cleaned or "untitled"


def load_sources(sources_path: Path) -> list[dict[str, Any]]:
    """Load and validate source definitions from a YAML file."""
    data = yaml.safe_load(sources_path.read_text(encoding="utf-8")) or {}
    sources = data.get("sources", [])
    if not isinstance(sources, list):
        raise ValueError(f"'sources' in {sources_path} must be a list")

    validated: list[dict[str, Any]] = []
    for idx, src in enumerate(sources):
        if not isinstance(src, dict):
            raise ValueError(f"Source #{idx} in {sources_path} must be a mapping")
        src_type = src.get("type")
        tier = src.get("tier")
        if src_type not in ("youtube_channel", "rss"):
            raise ValueError(f"Unsupported source type {src_type!r} for {src.get('name')!r}")
        if tier not in (1, 2):
            raise ValueError(f"Tier must be 1 or 2 for {src.get('name')!r}, got {tier!r}")
        min_words = src.get("min_words")
        if min_words is not None and (
            isinstance(min_words, bool) or not isinstance(min_words, int) or min_words < 0
        ):
            raise ValueError(
                f"min_words must be a non-negative integer for {src.get('name')!r}, "
                f"got {min_words!r}"
            )
        for key in ("include_patterns", "exclude_patterns"):
            patterns = src.get(key)
            if patterns is None:
                continue
            if not isinstance(patterns, list) or not all(isinstance(p, str) for p in patterns):
                raise ValueError(f"{key} must be a list of regex strings for {src.get('name')!r}")
            for pat in patterns:
                try:
                    re.compile(pat)
                except re.error as exc:
                    raise ValueError(
                        f"Invalid regex {pat!r} in {key} for {src.get('name')!r}: {exc}"
                    ) from exc
        validated.append(src)
    return validated


ARXIV_PATH_RE = re.compile(r"^/(?:abs|html|pdf)/(\d{4}\.\d+(?:v\d+)?)(?:\.pdf)?/?$")


def canonicalize_url(url: str) -> str:
    """Normalize a URL for duplicate detection across feeds and direct fetches."""
    raw = url.strip()
    if not raw:
        return ""
    parsed = urlparse(raw)
    if not parsed.scheme or not parsed.netloc:
        return raw
    host = parsed.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = parsed.path.rstrip("/") or "/"
    if host == "arxiv.org":
        match = ARXIV_PATH_RE.match(parsed.path)
        if match:
            paper_id = re.sub(r"v\d+$", "", match.group(1))
            return f"https://arxiv.org/abs/{paper_id}"
    query_pairs = [
        (k, v)
        for k, v in parse_qs(parsed.query, keep_blank_values=True).items()
        if not k.lower().startswith("utm_")
    ]
    query = "&".join(f"{k}={v}" for k, vals in sorted(query_pairs) for v in vals)
    return f"https://{host}{path}" + (f"?{query}" if query else "")


def is_processed(state: dict[str, Any], item_id: str, url: str) -> bool:
    """Return True if an item ID or URL has already been recorded in state."""
    processed = state.get("processed", {})
    if item_id in processed:
        return True
    target = canonicalize_url(url)
    for entry in processed.values():
        if not isinstance(entry, dict):
            continue
        entry_url = entry.get("url")
        if entry_url == url or (
            isinstance(entry_url, str) and target and canonicalize_url(entry_url) == target
        ):
            return True
    return False


def mark_processed(
    state: dict[str, Any],
    item_id: str,
    url: str,
    title: str,
    source: str,
    path: Path,
) -> None:
    """Record a successfully ingested item in state."""
    state.setdefault("processed", {})[item_id] = {
        "url": url,
        "title": title,
        "source": source,
        "path": str(path).replace("\\", "/"),
        "fetched_at": datetime.now(UTC).isoformat(),
        "compilation_status": "pending",
    }


def mark_filtered(
    state: dict[str, Any],
    item_id: str,
    url: str,
    title: str,
    source: str,
    reason: str,
) -> None:
    """Record a pre-ingestion filtered item in state so it is not re-fetched."""
    state.setdefault("processed", {})[item_id] = {
        "url": url,
        "title": title,
        "source": source,
        "status": "skipped_filter",
        "reason": reason,
        "filtered_at": datetime.now(UTC).isoformat(),
    }


class FetchLedger:
    """Coordinate archive publication and retries across both fetchers."""

    def __init__(self, state_path: Path, output_dir: Path) -> None:
        self.state_path = state_path.resolve()
        self.output_dir = output_dir.resolve()

    def _ledger_path(self, path: Path) -> Path:
        path = path.resolve()
        if path.is_relative_to(self.state_path.parent):
            return path.relative_to(self.state_path.parent)
        return path

    def _contains_or_recovers(self, state: dict[str, Any], item_id: str, url: str) -> bool:
        if is_processed(state, item_id, url):
            return True

        # Only inspect untracked archive files. A process may have published one before
        # it could replace the ledger, even if its retry discovers a new title or tag.
        known_paths = {
            self.state_path.parent / entry["path"]
            for entry in state["processed"].values()
            if isinstance(entry, dict) and isinstance(entry.get("path"), str)
        }
        for path in sorted(self.output_dir.rglob("*.md")):
            if path in known_paths or not path.is_file():
                continue
            meta = read_frontmatter(path)
            archived_url = meta.get("url")
            if not isinstance(archived_url, str):
                continue
            same_video = item_id.startswith("youtube:") and extract_youtube_video_id(
                {"link": archived_url}
            ) == item_id.removeprefix("youtube:")
            same_url = url == archived_url or (
                bool(url) and canonicalize_url(url) == canonicalize_url(archived_url)
            )
            if not same_url and not same_video:
                continue
            tag = meta.get("research_tag")
            source = str(meta.get("source") or (f"research:{tag}" if tag else "research"))
            mark_processed(
                state,
                item_id,
                archived_url,
                str(meta.get("title") or path.stem),
                source,
                self._ledger_path(path),
            )
            save_state(self.state_path, state)
            logger.info("Recovered archived source %s -> %s", archived_url, path)
            return True
        return False

    def contains(self, item_id: str, url: str, *, dry_run: bool = False) -> bool:
        """Check before fetching, repairing completed archives when allowed to write."""
        if dry_run:
            return is_processed(load_state(self.state_path), item_id, url)
        with state_lock(self.state_path):
            return self._contains_or_recovers(load_state(self.state_path), item_id, url)

    def record_result(
        self,
        item_id: str,
        url: str,
        title: str,
        source: str,
        *,
        write_archive: Callable[[], Path] | None = None,
        filter_reason: str = "",
    ) -> str:
        """Recheck after network I/O and record a filter or archive under one lock."""
        with state_lock(self.state_path):
            state = load_state(self.state_path)
            if self._contains_or_recovers(state, item_id, url):
                return "skipped_existing"
            if write_archive is None:
                mark_filtered(state, item_id, url, title, source, filter_reason)
                save_state(self.state_path, state)
                return "skipped_filter"
            path = write_archive()
            mark_processed(state, item_id, url, title, source, self._ledger_path(path))
            save_state(self.state_path, state)
            logger.info("Archived %s -> %s", url, path)
            return "written"


def passes_pattern_filters(
    title: str,
    url: str,
    include_patterns: list[str] | None = None,
    exclude_patterns: list[str] | None = None,
) -> tuple[bool, str | None]:
    """Check whether title + URL satisfy optional include and exclude regex filters."""
    target = f"{title} {url}"
    if include_patterns and not any(re.search(pat, target) for pat in include_patterns):
        return False, "include_patterns"
    if exclude_patterns:
        for pat in exclude_patterns:
            if re.search(pat, target):
                return False, f"exclude_patterns:{pat}"
    return True, None


def format_frontmatter(
    title: str,
    url: str,
    published: str,
    source: str,
    tier: int,
) -> str:
    """Render YAML frontmatter block for a raw Markdown document."""
    metadata = {
        "title": title,
        "url": url,
        "published": published,
        "source": source,
        "tier": tier,
    }
    dumped = yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True, default_flow_style=False)
    return f"---\n{dumped.strip()}\n---\n\n"


def parse_published_date(entry: Any) -> str:
    """Extract YYYY-MM-DD publication date from a feedparser or yt-dlp entry."""
    for field in ("published_parsed", "updated_parsed"):
        parsed = entry.get(field) if isinstance(entry, dict) else getattr(entry, field, None)
        if parsed is not None:
            return time.strftime("%Y-%m-%d", parsed)

    upload_date = entry.get("upload_date") if isinstance(entry, dict) else None
    if isinstance(upload_date, str) and len(upload_date) == 8 and upload_date.isdigit():
        return f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:8]}"

    timestamp = entry.get("timestamp") if isinstance(entry, dict) else None
    if isinstance(timestamp, (int, float)):
        return datetime.fromtimestamp(timestamp, tz=UTC).strftime("%Y-%m-%d")

    return datetime.now(UTC).strftime("%Y-%m-%d")


YOUTUBE_HOSTS = frozenset({"youtube.com", "www.youtube.com", "m.youtube.com"})
YOUTU_BE_HOSTS = frozenset({"youtu.be", "www.youtu.be"})


def extract_youtube_video_id(entry: Any) -> str | None:
    """Extract a YouTube video ID from a feedparser or yt-dlp entry."""
    if isinstance(entry, dict):
        yt_id = entry.get("yt_videoid")
        if isinstance(yt_id, str) and yt_id:
            return yt_id

        raw_id = entry.get("id")
        if isinstance(raw_id, str) and raw_id:
            if raw_id.startswith("yt:video:"):
                return raw_id.split(":")[-1]
            if len(raw_id) == 11 and "/" not in raw_id:
                return raw_id

    link = entry.get("link") or entry.get("url") if isinstance(entry, dict) else None
    if not isinstance(link, str) or not link:
        return None

    parsed = urlparse(link)
    host = parsed.netloc.lower().split(":")[0]
    if host in YOUTU_BE_HOSTS:
        candidate = parsed.path.lstrip("/").split("/")[0]
        return candidate or None

    if host not in YOUTUBE_HOSTS:
        return None

    query_v = parse_qs(parsed.query).get("v")
    if query_v:
        return query_v[0]

    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) >= 2 and parts[0] in ("shorts", "embed", "live"):
        return parts[1]
    return None


def merge_transcript_snippets(
    snippets: Iterable[Any],
    max_chars: int = 450,
    pause_threshold: float = 3.0,
) -> str:
    """Merge fragmented subtitle snippets into readable Markdown paragraphs."""
    paragraphs: list[str] = []
    buffer: list[str] = []
    buffer_len = 0
    prev_end: float | None = None

    for snippet in snippets:
        if isinstance(snippet, dict):
            raw_text = snippet.get("text", "")
            start = snippet.get("start")
            duration = snippet.get("duration")
        else:
            raw_text = getattr(snippet, "text", "")
            start = getattr(snippet, "start", None)
            duration = getattr(snippet, "duration", None)

        text = " ".join(str(raw_text).split())
        if not text:
            continue

        has_long_pause = (
            prev_end is not None
            and isinstance(start, (int, float))
            and (start - prev_end) >= pause_threshold
        )
        if buffer and has_long_pause:
            paragraphs.append(" ".join(buffer))
            buffer = []
            buffer_len = 0

        buffer.append(text)
        buffer_len += len(text) + 1

        if isinstance(start, (int, float)):
            dur = float(duration) if isinstance(duration, (int, float)) else 0.0
            prev_end = float(start) + dur

        ends_sentence = text.endswith((".", "!", "?", '."', '!"', '?"'))
        if buffer_len >= max_chars and ends_sentence:
            paragraphs.append(" ".join(buffer))
            buffer = []
            buffer_len = 0

    if buffer:
        paragraphs.append(" ".join(buffer))

    return "\n\n".join(paragraphs)


def fetch_youtube_entries(
    source: dict[str, Any],
    backfill: bool = False,
) -> list[dict[str, Any]]:
    """Fetch video entries for a YouTube channel via Atom RSS or yt-dlp flat extraction."""
    channel_id = source.get("channel_id")
    handle = source.get("handle")

    if not backfill:
        if not channel_id:
            raise ValueError(f"YouTube source {source.get('name')!r} requires 'channel_id'")
        feed_url = YOUTUBE_ATOM_URL.format(channel_id=channel_id)
        parsed = feedparser.parse(feed_url)
        return [dict(entry) for entry in parsed.entries]

    if channel_id:
        channel_url = f"https://www.youtube.com/channel/{channel_id}/videos"
    elif handle:
        normalized_handle = handle if str(handle).startswith("@") else f"@{handle}"
        channel_url = f"https://www.youtube.com/{normalized_handle}/videos"
    else:
        raise ValueError(
            f"YouTube source {source.get('name')!r} requires 'channel_id' or 'handle'"
        )

    ydl_opts = {
        "extract_flat": True,
        "skip_download": True,
        "ignoreerrors": True,
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(channel_url, download=False)

    if not info or "entries" not in info:
        return []

    entries: list[dict[str, Any]] = []
    for item in info["entries"]:
        if not item:
            continue
        vid = item.get("id")
        if vid and not item.get("link"):
            item = {**item, "link": f"https://www.youtube.com/watch?v={vid}"}
        entries.append(item)
    return entries


def fetch_youtube_transcript(
    video_id: str,
    api: YouTubeTranscriptApi | None = None,
) -> str | None:
    """Fetch and merge English captions for a YouTube video, returning None if unavailable."""
    client = api or YouTubeTranscriptApi()
    try:
        fetched = client.fetch(video_id, languages=["en", "en-US", "en-GB"])
    except YouTubeTranscriptApiException as exc:
        logger.warning("Transcript unavailable for video %s: %s", video_id, exc)
        return None

    merged = merge_transcript_snippets(fetched)
    if not merged.strip():
        logger.warning("Empty transcript for video %s", video_id)
        return None
    return merged


def fetch_rss_entries(source: dict[str, Any]) -> list[dict[str, Any]]:
    """Fetch entries from an RSS or Atom feed."""
    url = source.get("url")
    if not url:
        raise ValueError(f"RSS source {source.get('name')!r} requires 'url'")
    parsed = feedparser.parse(url)
    return [dict(entry) for entry in parsed.entries]


def _resolve_jepsen_analysis_url(url: str, html: str) -> str | None:
    """Extract the linked /analyses/... report URL from a Jepsen blog stub."""
    parsed = urlparse(url)
    host = parsed.netloc.lower().split(":")[0]
    if host not in ("jepsen.io", "www.jepsen.io") or not parsed.path.startswith("/blog/"):
        return None
    match = re.search(
        r'href=["\']((?:https?://(?:www\.)?jepsen\.io)?/analyses/[^"\'#\s>]+)',
        html,
    )
    if not match:
        return None
    return urljoin("https://jepsen.io", match.group(1))


def fetch_article_markdown(url: str) -> str | None:
    """Download an article URL and extract clean Markdown body text via trafilatura."""
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        logger.warning("Failed to download article URL: %s", url)
        return None

    analysis_url = _resolve_jepsen_analysis_url(url, downloaded)
    if analysis_url:
        logger.info("Following Jepsen analysis link %s -> %s", url, analysis_url)
        analysis_html = trafilatura.fetch_url(analysis_url)
        if analysis_html:
            downloaded = analysis_html
        else:
            logger.warning("Failed to download Jepsen analysis URL: %s", analysis_url)

    extracted = trafilatura.extract(
        downloaded,
        output_format="markdown",
        include_links=True,
    )
    if not extracted or not extracted.strip():
        logger.warning("Failed to extract Markdown from URL: %s", url)
        return None
    return extracted.strip()


def write_exclusive_markdown(
    target_dir: Path,
    date_prefix: str,
    title: str,
    item_id: str,
    content: str,
) -> Path:
    """Create a new Markdown file exclusively without ever overwriting an existing file."""
    target_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(title)
    short_hash = hashlib.sha256(item_id.encode("utf-8")).hexdigest()[:6]

    stem = f"{date_prefix}-{slug}"
    # Stage beside the archive root so a killed writer leaves no partial file in raw/.
    with staged_text(target_dir.parent.parent, content, ".archive-") as staged_path:
        candidate = target_dir / f"{stem}.md"
        counter = 0
        while True:
            try:
                os.link(staged_path, candidate)
            except FileExistsError:
                counter += 1
                suffix = short_hash if counter == 1 else f"{short_hash}-{counter}"
                candidate = target_dir / f"{stem}-{suffix}.md"
                continue
            sync_directory(target_dir)
            return candidate


def write_raw_document(
    output_dir: Path,
    subdir: str,
    published: str,
    title: str,
    url: str,
    source_name: str,
    tier: int,
    body: str,
    item_id: str,
) -> Path:
    """Write a raw Markdown document with YAML frontmatter without overwriting existing files."""
    frontmatter = format_frontmatter(
        title=title,
        url=url,
        published=published,
        source=source_name,
        tier=tier,
    )
    return write_exclusive_markdown(
        target_dir=output_dir / subdir,
        date_prefix=published,
        title=title,
        item_id=item_id,
        content=f"{frontmatter}{body.rstrip()}\n",
    )


def run_ingest(
    sources_path: Path,
    state_path: Path,
    output_dir: Path,
    backfill: bool = False,
    limit: int | None = None,
    delay_range: tuple[float, float] = DEFAULT_DELAY_RANGE,
    dry_run: bool = False,
) -> dict[str, int]:
    """Run incremental ingestion across all configured sources."""
    sources = load_sources(sources_path)
    ledger = FetchLedger(state_path, output_dir)
    counts = {
        "written": 0,
        "skipped_existing": 0,
        "skipped_filter": 0,
        "skipped_unavailable": 0,
        "errors": 0,
    }
    yt_api = YouTubeTranscriptApi()
    fetched_yt_count = 0

    for source in sources:
        source_name = source["name"]
        source_type = source["type"]
        tier = int(source["tier"])
        include_patterns: list[str] = source.get("include_patterns") or []
        exclude_patterns: list[str] = source.get("exclude_patterns") or []
        raw_min_words = source.get("min_words")
        if raw_min_words is not None:
            min_words = int(raw_min_words)
        elif source_type == "rss":
            min_words = DEFAULT_RSS_MIN_WORDS
        else:
            min_words = 0

        try:
            if source_type == "youtube_channel":
                entries = fetch_youtube_entries(source, backfill=backfill)
            else:
                entries = fetch_rss_entries(source)
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to fetch feed for %s: %s", source_name, exc)
            counts["errors"] += 1
            continue

        if limit is not None:
            entries = entries[:limit]

        for entry in entries:
            title = str(entry.get("title") or "Untitled").strip()
            published = parse_published_date(entry)

            if source_type == "youtube_channel":
                video_id = extract_youtube_video_id(entry)
                if not video_id:
                    logger.warning("Skipping YouTube entry without video ID: %s", title)
                    counts["skipped_unavailable"] += 1
                    continue
                item_id = f"youtube:{video_id}"
                url = str(entry.get("link") or f"https://www.youtube.com/watch?v={video_id}")
                subdir = "talks"
            else:
                url = str(entry.get("link") or "").strip()
                if not url:
                    logger.warning("Skipping RSS entry without link: %s", title)
                    counts["skipped_unavailable"] += 1
                    continue
                item_id = str(entry.get("id") or url)
                subdir = "articles"

            if ledger.contains(item_id, url, dry_run=dry_run):
                counts["skipped_existing"] += 1
                continue

            passes, filter_reason = passes_pattern_filters(
                title=title,
                url=url,
                include_patterns=include_patterns,
                exclude_patterns=exclude_patterns,
            )
            if not passes:
                logger.info("Filtered (%s): %s (%s)", filter_reason, title, url)
                outcome = "skipped_filter"
                if not dry_run:
                    outcome = ledger.record_result(
                        item_id,
                        url,
                        title,
                        source_name,
                        filter_reason=filter_reason or "pattern_filter",
                    )
                counts[outcome] += 1
                continue

            if dry_run:
                logger.info("[dry-run] Would ingest %s (%s)", title, url)
                counts["written"] += 1
                continue

            try:
                if source_type == "youtube_channel":
                    assert video_id is not None
                    if fetched_yt_count > 0 and delay_range[1] > 0:
                        time.sleep(random.uniform(*delay_range))
                    fetched_yt_count += 1
                    body = fetch_youtube_transcript(video_id, api=yt_api)
                else:
                    body = fetch_article_markdown(url)
            except Exception as exc:  # noqa: BLE001
                logger.error("Error processing %s (%s): %s", title, url, exc)
                counts["errors"] += 1
                continue

            if body is None:
                counts["skipped_unavailable"] += 1
                continue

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
                    source_name,
                    filter_reason=f"min_words:{word_count}<{min_words}",
                )
                counts[outcome] += 1
                continue

            write_archive = partial(
                write_raw_document,
                output_dir=output_dir,
                subdir=subdir,
                published=published,
                title=title,
                url=url,
                source_name=source_name,
                tier=tier,
                body=body,
                item_id=item_id,
            )
            outcome = ledger.record_result(
                item_id, url, title, source_name, write_archive=write_archive
            )
            counts[outcome] += 1

    return counts


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Fetch engineering talks and articles into raw/."
    )
    parser.add_argument(
        "--sources",
        type=Path,
        default=Path("sources.yaml"),
        help="Path to sources.yaml (default: sources.yaml)",
    )
    parser.add_argument(
        "--state",
        type=Path,
        default=Path("state.json"),
        help="Path to state.json (default: state.json)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("raw"),
        help="Root output directory for raw talks/articles (default: raw)",
    )
    parser.add_argument(
        "--backfill",
        action="store_true",
        help="Use yt-dlp flat extraction to backfill YouTube channels.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional max number of entries to inspect per source.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List items that would be ingested without fetching bodies or writing files.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(message)s",
    )
    args = build_parser().parse_args(argv)
    counts = run_ingest(
        sources_path=args.sources,
        state_path=args.state,
        output_dir=args.output_dir,
        backfill=args.backfill,
        limit=args.limit,
        dry_run=args.dry_run,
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
