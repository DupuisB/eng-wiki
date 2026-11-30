"""Structural linter for the eng-wiki knowledge base."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

VALID_CONFIDENCE = {"low", "medium", "high"}
REQUIRED_FIELDS = ("topic", "confidence", "last_verified", "sources")
WIKI_SUBDIRS = ("guides", "concepts", "playbooks", "watchlist")
MAX_LINES = 260
WATCHLIST_TTL_DAYS = 60

INLINE_RAW_RE = re.compile(r"raw/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+")
INDEX_LINK_RE = re.compile(
    r"\[[^\]]+\]\(((?:guides|concepts|playbooks|watchlist)/[^)\s]+\.md)\)"
)
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)")
HARDCODED_COUNT_RE = re.compile(r"\b\d+\s+(?:total\s+|atomic\s+)?pages\b", re.IGNORECASE)
ATOMIC_SUBDIRS = ("concepts/", "playbooks/", "watchlist/")
MIN_ATOMIC_OUTGOING_LINKS = 2


@dataclass(frozen=True)
class LintIssue:
    """Single structural lint finding."""

    code: str
    path: str
    message: str

    def format(self) -> str:
        """Render a human-readable diagnostic line."""
        return f"[{self.code}] {self.path}: {self.message}"


def parse_frontmatter(text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Extract and parse YAML frontmatter from a Markdown document."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "missing opening '---' YAML frontmatter delimiter"

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        return None, "missing closing '---' YAML frontmatter delimiter"

    fm_raw = "\n".join(lines[1:end_idx])
    try:
        parsed = yaml.safe_load(fm_raw)
    except yaml.YAMLError as exc:
        return None, f"invalid YAML frontmatter: {exc}"

    if not isinstance(parsed, dict):
        return None, "YAML frontmatter must be a mapping"

    return parsed, None


def read_frontmatter(path: Path) -> dict[str, Any]:
    """Read a Markdown file's metadata without reading its body."""
    with path.open(encoding="utf-8") as handle:
        first = handle.readline()
        if first.strip() != "---":
            return {}
        lines = [first]
        for line in handle:
            lines.append(line)
            if line.strip() == "---":
                return parse_frontmatter("".join(lines))[0] or {}
    return {}


def _parse_iso_date(value: Any) -> dt.date | None:
    """Parse YYYY-MM-DD from a string or datetime.date (PyYAML auto-parses ISO dates)."""
    if isinstance(value, dt.datetime):
        return None
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def _collect_wiki_pages(wiki_dir: Path) -> list[Path]:
    """Return sorted Markdown files in wiki/{guides,concepts,playbooks,watchlist}/."""
    pages: list[Path] = []
    for subdir in WIKI_SUBDIRS:
        target = wiki_dir / subdir
        if target.is_dir():
            pages.extend(sorted(target.glob("*.md")))
    return pages


def _check_internal_links(
    page: Path, text: str, wiki_dir: Path, rel_to_repo: str
) -> tuple[list[LintIssue], set[str]]:
    """Verify relative markdown links and [[...]] wikilinks resolve inside wiki/."""
    issues: list[LintIssue] = []
    outgoing_rel_paths: set[str] = set()
    wiki_resolved = wiki_dir.resolve()

    # Strip fenced code blocks and inline code spans so code examples are not linted as links.
    cleaned = re.sub(r"```[\s\S]*?```", "", text)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)

    for raw_target in sorted(set(WIKILINK_RE.findall(cleaned))):
        slug = raw_target.strip().lstrip("/")
        if not slug.endswith(".md"):
            slug = f"{slug}.md"
        target_path = (wiki_dir / slug).resolve()
        if not target_path.is_file() or not target_path.is_relative_to(wiki_resolved):
            issues.append(
                LintIssue(
                    "BROKEN_WIKI_LINK",
                    rel_to_repo,
                    f"wikilink does not resolve to a file in wiki/: [[{raw_target}]]",
                )
            )
        else:
            outgoing_rel_paths.add(target_path.relative_to(wiki_resolved).as_posix())

    for raw_href in sorted(set(MD_LINK_RE.findall(cleaned))):
        href = raw_href.split("#", 1)[0].strip()
        if not href or href.startswith(("http://", "https://", "mailto:", "raw/")):
            continue
        if href.startswith("/"):
            candidate = wiki_dir / href.lstrip("/")
            if candidate.suffix != ".md":
                candidate = candidate.with_suffix(".md")
        else:
            candidate = page.parent / href
        resolved = candidate.resolve()
        if not resolved.is_file() or not resolved.is_relative_to(wiki_resolved):
            issues.append(
                LintIssue(
                    "BROKEN_WIKI_LINK",
                    rel_to_repo,
                    f"internal markdown link does not resolve in wiki/: {raw_href}",
                )
            )
        else:
            outgoing_rel_paths.add(resolved.relative_to(wiki_resolved).as_posix())

    return issues, outgoing_rel_paths


def lint_wiki(repo_root: Path, today: dt.date | None = None) -> list[LintIssue]:
    """Run all structural checks on wiki/ and return a sorted list of issues."""
    issues: list[LintIssue] = []
    wiki_dir = repo_root / "wiki"
    check_date = today or dt.date.today()

    if not wiki_dir.is_dir():
        return [LintIssue("MISSING_WIKI", "wiki", "wiki/ directory does not exist")]

    pages = _collect_wiki_pages(wiki_dir)
    actual_rel_paths: set[str] = set()
    outgoing_by_page: dict[str, set[str]] = {}
    guide_linked_pages: set[str] = set()

    for page in pages:
        rel_to_wiki = page.relative_to(wiki_dir).as_posix()
        rel_to_repo = page.relative_to(repo_root).as_posix()
        actual_rel_paths.add(rel_to_wiki)

        text = page.read_text(encoding="utf-8")
        line_count = len(text.splitlines())
        if line_count > MAX_LINES:
            issues.append(
                LintIssue(
                    "PAGE_TOO_LONG",
                    rel_to_repo,
                    f"{line_count} lines exceeds limit of {MAX_LINES}",
                )
            )

        meta, fm_err = parse_frontmatter(text)
        if fm_err is not None or meta is None:
            issues.append(
                LintIssue("INVALID_FRONTMATTER", rel_to_repo, fm_err or "invalid frontmatter")
            )
            continue

        for field in REQUIRED_FIELDS:
            if field not in meta or meta[field] is None:
                issues.append(
                    LintIssue(
                        "MISSING_FIELD",
                        rel_to_repo,
                        f"missing required frontmatter field '{field}'",
                    )
                )

        topic = meta.get("topic")
        if topic is not None and (not isinstance(topic, str) or not topic.strip()):
            issues.append(
                LintIssue("INVALID_TOPIC", rel_to_repo, "'topic' must be a non-empty string")
            )

        confidence = meta.get("confidence")
        if confidence is not None and confidence not in VALID_CONFIDENCE:
            issues.append(
                LintIssue(
                    "INVALID_CONFIDENCE",
                    rel_to_repo,
                    f"'confidence' must be one of {sorted(VALID_CONFIDENCE)}, got {confidence!r}",
                )
            )

        verified_date: dt.date | None = None
        if "last_verified" in meta and meta["last_verified"] is not None:
            verified_date = _parse_iso_date(meta["last_verified"])
            if verified_date is None:
                issues.append(
                    LintIssue(
                        "INVALID_DATE",
                        rel_to_repo,
                        f"'last_verified' must be YYYY-MM-DD, got {meta['last_verified']!r}",
                    )
                )

        sources = meta.get("sources")
        if sources is not None:
            if not isinstance(sources, list) or len(sources) == 0:
                issues.append(
                    LintIssue(
                        "EMPTY_SOURCES",
                        rel_to_repo,
                        "'sources' must be a non-empty list of raw/... paths",
                    )
                )
            else:
                seen_sources: set[str] = set()
                duplicate_sources: set[str] = set()
                for src in sources:
                    if not isinstance(src, str) or not src.startswith("raw/"):
                        issues.append(
                            LintIssue(
                                "INVALID_SOURCE_PATH",
                                rel_to_repo,
                                f"source entry must be a 'raw/...' path, got {src!r}",
                            )
                        )
                        continue
                    if src in seen_sources:
                        duplicate_sources.add(src)
                    seen_sources.add(src)
                    if not (repo_root / src).is_file():
                        issues.append(
                            LintIssue(
                                "MISSING_SOURCE_FILE",
                                rel_to_repo,
                                f"source path does not exist on disk: {src}",
                            )
                        )

                for dup in sorted(duplicate_sources):
                    issues.append(
                        LintIssue(
                            "DUPLICATE_SOURCE",
                            rel_to_repo,
                            f"duplicate source entry in frontmatter: {dup}",
                        )
                    )

                if confidence == "high" and len(seen_sources) < 2:
                    issues.append(
                        LintIssue(
                            "HIGH_CONFIDENCE_UNDER_SOURCED",
                            rel_to_repo,
                            f"confidence is 'high' but only {len(seen_sources)} "
                            "distinct source(s) listed (< 2)",
                        )
                    )

        # Verify every inline raw/... citation exists on disk.
        for match in sorted(set(INLINE_RAW_RE.findall(text))):
            if not (repo_root / match).is_file():
                issues.append(
                    LintIssue(
                        "BROKEN_RAW_CITATION",
                        rel_to_repo,
                        f"inline citation does not exist on disk: {match}",
                    )
                )

        # Verify internal wiki cross-links (relative markdown links and [[...]] wikilinks).
        link_issues, outgoing = _check_internal_links(page, text, wiki_dir, rel_to_repo)
        issues.extend(link_issues)
        outgoing_by_page[rel_to_wiki] = outgoing - {rel_to_wiki}
        if rel_to_wiki.startswith("guides/"):
            guide_linked_pages.update(outgoing)

        # Watchlist 60-day TTL check.
        if rel_to_wiki.startswith("watchlist/") and verified_date is not None:
            age_days = (check_date - verified_date).days
            if age_days > WATCHLIST_TTL_DAYS:
                issues.append(
                    LintIssue(
                        "TTL_EXPIRED",
                        rel_to_repo,
                        f"last_verified {verified_date.isoformat()} is {age_days} days old "
                        f"(>{WATCHLIST_TTL_DAYS}d TTL)",
                    )
                )

    # Check 1:1 parity with wiki/index.md.
    index_path = wiki_dir / "index.md"
    if not index_path.is_file():
        issues.append(LintIssue("MISSING_INDEX", "wiki/index.md", "wiki/index.md does not exist"))
    else:
        index_text = index_path.read_text(encoding="utf-8")
        indexed_paths = set(INDEX_LINK_RE.findall(index_text))

        for orphan in sorted(actual_rel_paths - indexed_paths):
            issues.append(
                LintIssue(
                    "ORPHAN_PAGE",
                    f"wiki/{orphan}",
                    "page exists on disk but is not linked in wiki/index.md",
                )
            )

        for dead in sorted(indexed_paths - actual_rel_paths):
            issues.append(
                LintIssue(
                    "DEAD_INDEX_LINK",
                    "wiki/index.md",
                    f"links to missing page: {dead}",
                )
            )
        for match in HARDCODED_COUNT_RE.findall(index_text):
            issues.append(
                LintIssue(
                    "HARDCODED_PAGE_COUNT",
                    "wiki/index.md",
                    f"contains hardcoded page count {match!r} that drifts over time",
                )
            )

    # Enforce CONNECT invariants on atomic pages (concepts/, playbooks/, watchlist/).
    for rel_to_wiki in sorted(outgoing_by_page):
        if not rel_to_wiki.startswith(ATOMIC_SUBDIRS):
            continue
        outgoing = outgoing_by_page[rel_to_wiki]
        if len(outgoing) < MIN_ATOMIC_OUTGOING_LINKS:
            issues.append(
                LintIssue(
                    "UNDER_LINKED_PAGE",
                    f"wiki/{rel_to_wiki}",
                    f"has {len(outgoing)} outgoing internal link(s) "
                    f"(< {MIN_ATOMIC_OUTGOING_LINKS})",
                )
            )
        if rel_to_wiki not in guide_linked_pages:
            issues.append(
                LintIssue(
                    "UNREACHABLE_FROM_GUIDE",
                    f"wiki/{rel_to_wiki}",
                    "atomic page is not linked from any guide in wiki/guides/",
                )
            )

    # Validate optional top-level portal pages (wiki/home.md, wiki/pillars.md):
    # length, frontmatter syntax (if present), citations, and internal links.
    for portal_name in ("home.md", "pillars.md"):
        portal_path = wiki_dir / portal_name
        if not portal_path.is_file():
            continue
        portal_text = portal_path.read_text(encoding="utf-8")
        portal_rel = portal_path.relative_to(repo_root).as_posix()
        portal_lines = len(portal_text.splitlines())
        if portal_lines > MAX_LINES:
            issues.append(
                LintIssue(
                    "PAGE_TOO_LONG",
                    portal_rel,
                    f"{portal_lines} lines exceeds limit of {MAX_LINES}",
                )
            )
        if portal_name == "home.md":
            for match in HARDCODED_COUNT_RE.findall(portal_text):
                issues.append(
                    LintIssue(
                        "HARDCODED_PAGE_COUNT",
                        portal_rel,
                        f"contains hardcoded page count {match!r} that drifts over time",
                    )
                )
        if portal_text.startswith("---"):
            _, portal_fm_err = parse_frontmatter(portal_text)
            if portal_fm_err is not None:
                issues.append(LintIssue("INVALID_FRONTMATTER", portal_rel, portal_fm_err))
        for match in sorted(set(INLINE_RAW_RE.findall(portal_text))):
            if not (repo_root / match).is_file():
                issues.append(
                    LintIssue(
                        "BROKEN_RAW_CITATION",
                        portal_rel,
                        f"inline citation does not exist on disk: {match}",
                    )
                )
        portal_link_issues, _ = _check_internal_links(
            portal_path, portal_text, wiki_dir, portal_rel
        )
        issues.extend(portal_link_issues)

    return issues


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for wiki structural linting."""
    parser = argparse.ArgumentParser(description="Lint structural invariants in wiki/.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (defaults to parent of scripts/).",
    )
    args = parser.parse_args(argv)

    issues = lint_wiki(args.root.resolve())
    if issues:
        for issue in issues:
            print(issue.format(), file=sys.stderr)
        print(f"Found {len(issues)} wiki lint issue(s).", file=sys.stderr)
        return 1

    print("wiki lint passed: 0 issues.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
