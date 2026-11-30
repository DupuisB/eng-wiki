"""Inspect the compilation queue and find relevant wiki pages."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.lint_wiki import INDEX_LINK_RE, read_frontmatter  # noqa: E402
from scripts.wiki_ledger import load_state, save_state, state_lock  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent


def archive_path(root: Path, entry: dict[str, Any]) -> Path | None:
    """Resolve a ledger entry to an existing file inside the archive."""
    value = entry.get("path")
    if not isinstance(value, str) or not value:
        return None
    path = (root / value).resolve()
    if path.is_relative_to((root / "raw").resolve()) and path.is_file():
        return path
    return None


def pending_queue(root: Path, tag: str | None = None) -> list[dict[str, Any]]:
    """List archived, explicitly pending items, optionally for one research tag."""
    items = load_state(root / "state.json")["processed"]
    pending = []
    for item_id, entry in sorted(items.items()):
        if not isinstance(entry, dict) or entry.get("compilation_status") != "pending":
            continue
        if tag is not None and entry.get("source") != f"research:{tag}":
            continue
        if archive_path(root, entry) is not None:
            pending.append({**entry, "id": item_id})
    return pending


def mark_compiled(root: Path, status: str, item_ids: list[str]) -> None:
    """Record terminal statuses without replacing concurrent fetcher updates."""
    state_path = root / "state.json"
    with state_lock(state_path):
        state = load_state(state_path)
        items = state["processed"]
        for item_id in item_ids:
            entry = items.get(item_id)
            if (
                not isinstance(entry, dict)
                or entry.get("compilation_status") not in ("pending", status)
                or archive_path(root, entry) is None
            ):
                raise ValueError(f"Item has no pending archive for this transition: {item_id}")
        for item_id in item_ids:
            items[item_id]["compilation_status"] = status
        save_state(state_path, state)


def search_catalog(root: Path, keywords: list[str], pillar: int | None, limit: int) -> list[str]:
    """Search index entries and Markdown frontmatter without reading page bodies."""
    wiki = root / "wiki"
    terms = " ".join(keywords).casefold().split()
    allowed = None
    if pillar is not None:
        mapping = (wiki / "pillars.md").read_text(encoding="utf-8")
        section = re.search(rf"^### {pillar}\. .*?(?=^### |\Z)", mapping, re.MULTILINE | re.DOTALL)
        allowed = set(INDEX_LINK_RE.findall(section[0])) if section else set()

    matches = []
    for line in (wiki / "index.md").read_text(encoding="utf-8").splitlines():
        link = INDEX_LINK_RE.search(line)
        if link is None or (allowed is not None and link[1] not in allowed):
            continue
        page = (wiki / link[1]).resolve()
        if not page.is_relative_to(wiki.resolve()) or not page.is_file():
            continue
        meta = read_frontmatter(page)
        if all(term in f"{line} {meta}".casefold() for term in terms):
            label = meta.get("topic") or link[0].split("](", 1)[0][1:]
            summary = line[link.end() :].lstrip(": ")
            matches.append(f"wiki/{link[1]}\t{label}\t{summary}".rstrip())
            if len(matches) == limit:
                break
    return matches


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Repository root directory")
    commands = parser.add_subparsers(dest="command", required=True)
    queue = commands.add_parser("queue", help="List pending archives as JSON")
    queue.add_argument("--tag", help="Restrict results to one fetch_url.py research tag")
    mark = commands.add_parser("mark", help="Mark archived items by queue ID after validation")
    mark.add_argument("status", choices=("ingested", "rejected_signal"))
    mark.add_argument("item_ids", nargs="+")
    search = commands.add_parser("search", help="Find catalog entries by keyword or pillar")
    search.add_argument("keywords", nargs="*")
    search.add_argument("--pillar", type=int, choices=range(1, 17), metavar="1–16")
    search.add_argument("--limit", type=int, default=20)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == "queue":
            print(json.dumps(pending_queue(root, args.tag), indent=2, ensure_ascii=False))
        elif args.command == "mark":
            mark_compiled(root, args.status, args.item_ids)
        else:
            if (not args.keywords and args.pillar is None) or args.limit < 1:
                parser.error("search requires keywords or --pillar and a positive --limit")
            for match in search_catalog(root, args.keywords, args.pillar, args.limit):
                print(match)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
