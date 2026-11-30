"""Print changed wiki claims and their archived evidence for source review."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache
from pathlib import Path, PurePosixPath
from typing import TextIO

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.lint_wiki import INLINE_RAW_RE, parse_frontmatter  # noqa: E402

DEFAULT_RANGE = "origin/main...HEAD"
CLAIM_RE = re.compile(
    r"\d|[%×‰]|\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"\w+teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|"
    r"million|billion|percent|half|double|triple|must|should|shall|always|never|required|"
    r"requires?|mandatory|recommend(?:s|ed)?|avoid|use|ensure|prefer|choose|only|adopt|"
    r"do not|best practice)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Hunk:
    old_path: str | None
    new_path: str | None
    header: str
    lines: list[str]


def git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, encoding="utf-8", check=check
    )


def endpoints(root: Path, revision_range: str) -> tuple[str, str]:
    left, dots, right = revision_range.partition("...")
    if not dots:
        left, dots, right = revision_range.partition("..")
    if not dots:
        raise ValueError("Pass a git range in BASE..HEAD or BASE...HEAD form.")
    base = git(root, "rev-parse", "--verify", "--end-of-options", f"{left or 'HEAD'}^{{commit}}")
    head = git(root, "rev-parse", "--verify", "--end-of-options", f"{right or 'HEAD'}^{{commit}}")
    if dots == "...":
        base = git(root, "merge-base", base.stdout.strip(), head.stdout.strip())
    return base.stdout.strip(), head.stdout.strip()


def changed_hunks(diff: str) -> Iterator[Hunk]:
    old_path = new_path = header = None
    lines: list[str] = []
    for line in diff.removesuffix("\n").split("\n"):
        if line.startswith(("diff --git ", "@@ ")):
            if header is not None:
                yield Hunk(old_path, new_path, header, lines)
            lines = []
            if line.startswith("@@ "):
                header = line
            else:
                old_path = new_path = header = None
        elif header is not None:
            lines.append(line)
        elif line.startswith("--- a/"):
            old_path = line.removeprefix("--- a/").rstrip("\t")
        elif line.startswith("+++ b/"):
            new_path = line.removeprefix("+++ b/").rstrip("\t")
    if header is not None:
        yield Hunk(old_path, new_path, header, lines)


def cited_paths(lines: list[str], page: str) -> set[str]:
    citations = set(INLINE_RAW_RE.findall("\n".join(lines)))
    if not citations:
        metadata, _ = parse_frontmatter(page)
        sources = (metadata or {}).get("sources")
        if isinstance(sources, list):
            citations.update(source for source in sources if isinstance(source, str))
    return {
        path
        for path in citations
        if path.startswith("raw/") and ".." not in PurePosixPath(path).parts
    }


def write_review(root: Path, revision_range: str, output: TextIO) -> None:
    """Use the diff's committed trees so local edits cannot change the evidence."""
    base, head = endpoints(root, revision_range)
    diff = git(
        root,
        "-c",
        "core.quotePath=false",
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--no-color",
        "--src-prefix=a/",
        "--dst-prefix=b/",
        "--unified=3",
        base,
        head,
        "--",
        "wiki/",
    ).stdout

    @cache
    def read_blob(ref: str, path: str) -> str:
        result = git(root, "cat-file", "blob", f"{ref}:{path}", check=False)
        return result.stdout if result.returncode == 0 else ""

    evidence: set[str] = set()
    for hunk in changed_hunks(diff):
        path = hunk.new_path or hunk.old_path
        if path is None or not any(
            CLAIM_RE.search(INLINE_RAW_RE.sub("", line[1:])) for line in hunk.lines
        ):
            continue
        print(f"\n{path} {hunk.header}\n" + "\n".join(hunk.lines), file=output)
        sources = set()
        if hunk.new_path:
            new_lines = [line[1:] for line in hunk.lines if line.startswith((" ", "+"))]
            sources.update(cited_paths(new_lines, read_blob(head, hunk.new_path)))
        if hunk.old_path and any(line.startswith("-") for line in hunk.lines):
            old_lines = [line[1:] for line in hunk.lines if line.startswith((" ", "-"))]
            sources.update(cited_paths(old_lines, read_blob(base, hunk.old_path)))
        print("Cited archives: " + (", ".join(sorted(sources)) or "none found"), file=output)
        evidence.update(sources)

    for path in sorted(evidence):
        source = read_blob(head, path) or read_blob(base, path)
        print(f"\n--- Archive {path} ---", file=output)
        print(source.rstrip() if source else "Archive absent from both diff trees.", file=output)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("range", nargs="?", default=DEFAULT_RANGE, help="Git range to review")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args(argv)
    try:
        write_review(args.root, args.range, sys.stdout)
    except subprocess.CalledProcessError as exc:
        parser.exit(1, exc.stderr)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
