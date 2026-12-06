"""Deterministic fixtures for the acquisition, compilation, and review handoffs."""

from __future__ import annotations

import json
import multiprocessing
import subprocess
import sys
from multiprocessing.synchronize import Barrier
from pathlib import Path
from unittest.mock import patch

import pytest

from scripts import fetch_sources, fetch_url
from scripts.wiki_ledger import load_state, save_state

REPO = Path(__file__).resolve().parent.parent


def run_script(root: Path, script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(REPO / "scripts" / script), "--root", str(root), *args],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )


def test_pending_queue_ignores_filtered_records_without_archives(tmp_path: Path) -> None:
    state_path = tmp_path / "state.json"
    items = {str(index): {"status": "skipped_filter"} for index in range(78)}
    save_state(state_path, {"processed": items})

    result = run_script(tmp_path, "wiki_queue.py", "queue")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == []

    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "existing.md").write_text("Evidence.\n", encoding="utf-8")
    items.update(
        {
            "missing": {"compilation_status": "pending", "path": "raw/missing.md"},
            "legacy": {"path": "raw/existing.md"},
            "outside": {"compilation_status": "pending", "path": "state.json"},
            "ready": {"compilation_status": "pending", "path": "raw/existing.md"},
        }
    )
    save_state(state_path, {"processed": items})
    result = run_script(tmp_path, "wiki_queue.py", "queue")
    assert result.returncode == 0, result.stderr
    assert [entry["id"] for entry in json.loads(result.stdout)] == ["ready"]


def test_interrupted_archive_is_reconciled_without_refetch(tmp_path: Path) -> None:
    url = "https://example.org/report"
    state_path = tmp_path / "state.json"
    raw = tmp_path / "raw"
    save_state(state_path, {"processed": {"prior": {"status": "skipped_filter"}}})
    body = "Original archive evidence."

    with (
        patch.object(
            fetch_url, "fetch_article_with_metadata", return_value=("Report", "2026-11-30", body)
        ),
        patch.object(Path, "replace", side_effect=OSError("interrupted ledger write")),
        pytest.raises(OSError, match="interrupted ledger write"),
    ):
        fetch_url.fetch_urls([url], state_path, raw, tag="original-batch", min_words=0)

    (archive,) = raw.rglob("*.md")
    text = archive.read_text(encoding="utf-8")
    assert text.endswith(f"{body}\n")
    assert set(load_state(state_path)["processed"]) == {"prior"}
    assert not list(tmp_path.glob(".state.json.*.tmp"))

    with patch.object(fetch_url, "fetch_article_with_metadata") as fetch:
        result = fetch_url.fetch_urls([url], state_path, raw, tag="later-batch")
        fetch.assert_not_called()

    assert result["skipped_existing"] == 1
    items = load_state(state_path)["processed"]
    assert set(items) == {"prior", url}
    assert items[url]["path"] == archive.relative_to(tmp_path).as_posix()
    assert items[url]["source"] == "research:original-batch"
    assert items[url]["compilation_status"] == "pending"
    assert list(raw.rglob("*.md")) == [archive]
    assert archive.read_text(encoding="utf-8") == text


def fetch_in_process(root: Path, barrier: Barrier, url: str, research: bool) -> None:
    """Make feed and URL fetchers complete network I/O at the same time."""
    state_path = root / "state.json"
    raw = root / "raw"
    body = "Mocked primary source evidence."

    def download(_: str) -> str:
        barrier.wait(timeout=10)
        return body

    def research_download(link: str) -> tuple[str, str, str]:
        return "Same headline", "2026-11-30", download(link)

    if research:
        with patch.object(fetch_url, "fetch_article_with_metadata", research_download):
            fetch_url.fetch_urls([url], state_path, raw, tag="batch", min_words=0)
    else:
        entries = [{"id": "feed-item", "title": "Same headline", "link": url}]
        with (
            patch.object(fetch_sources, "fetch_rss_entries", return_value=entries),
            patch.object(fetch_sources, "fetch_article_markdown", download),
        ):
            counts = fetch_sources.run_ingest(root / "sources.yaml", state_path, raw)
            assert counts["errors"] == 0


@pytest.mark.parametrize("same_url", [False, True])
def test_feed_and_research_processes_preserve_ledger_under_concurrency(
    tmp_path: Path, same_url: bool
) -> None:
    (tmp_path / "sources.yaml").write_text(
        "sources:\n"
        "  - {name: Feed, type: rss, tier: 1, url: 'https://example.org/rss', min_words: 0}\n",
        encoding="utf-8",
    )
    feed_url = "https://example.org/feed-article"
    research_url = feed_url if same_url else "https://example.org/research-article"
    context = multiprocessing.get_context("spawn")
    barrier = context.Barrier(2)
    workers = [
        context.Process(target=fetch_in_process, args=(tmp_path, barrier, feed_url, False)),
        context.Process(target=fetch_in_process, args=(tmp_path, barrier, research_url, True)),
    ]
    for worker in workers:
        worker.start()
    try:
        for worker in workers:
            worker.join(timeout=20)
            assert worker.exitcode == 0
    finally:
        for worker in workers:
            if worker.is_alive():
                worker.kill()
                worker.join()
            worker.close()

    records = load_state(tmp_path / "state.json")["processed"].values()
    assert {record["url"] for record in records} == {feed_url, research_url}
    archives = {path.relative_to(tmp_path).as_posix() for path in (tmp_path / "raw").rglob("*.md")}
    assert len(records) == len(archives) == len({feed_url, research_url})
    assert {record["path"] for record in records} == archives


def write_page(path: Path, topic: str, source: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\ntopic: {topic}\nconfidence: medium\nlast_verified: 2026-11-30\n"
        f"sources:\n  - {source}\n---\n\n{body}\n",
        encoding="utf-8",
    )


def test_scoped_research_compiles_links_validates_and_marks_in_order(tmp_path: Path) -> None:
    ingest_skill = (REPO / ".agents/skills/ingest/SKILL.md").read_text(encoding="utf-8")
    research_skill = (REPO / ".agents/skills/research/SKILL.md").read_text(encoding="utf-8")
    queue_command = 'uv run python scripts/wiki_queue.py queue --tag "$research_batch"'
    assert queue_command in research_skill
    steps = [
        queue_command,
        "Triage & Compile Each",
        "Add an incoming link",
        "uv run python scripts/lint_wiki.py",
        "uv run python scripts/wiki_queue.py mark ingested",
    ]
    positions = [ingest_skill.index(step) for step in steps]
    assert positions == sorted(positions)

    tag = "recovery-2026-11-30"
    batch_url = "https://example.org/recovery"
    unrelated_url = "https://example.org/unrelated"
    with patch.object(fetch_url, "fetch_article_with_metadata") as fetch:
        fetch.side_effect = [
            ("Unrelated", "2026-11-30", "Other."),
            ("Recovery", "2026-11-30", "Evidence."),
        ]
        for url, label in [(unrelated_url, "unrelated"), (batch_url, tag)]:
            fetch_url.fetch_urls(
                [url], tmp_path / "state.json", tmp_path / "raw", tag=label, min_words=0
            )

    queue = run_script(tmp_path, "wiki_queue.py", "queue", "--tag", tag)
    assert queue.returncode == 0, queue.stderr
    (entry,) = json.loads(queue.stdout)
    assert entry["id"] == batch_url
    source = entry["path"]
    wiki = tmp_path / "wiki"
    guide = wiki / "guides/overview.md"
    write_page(guide, "Overview", source, "The background to this workflow.")
    write_page(wiki / "guides/storage.md", "Storage", source, "Durable archives.")
    write_page(
        wiki / "concepts/recovery.md",
        "URL provenance",
        source,
        "[Overview](../guides/overview.md) and [Storage](../guides/storage.md).",
    )
    (wiki / "index.md").write_text(
        "- [Overview](guides/overview.md): guide\n- [Storage](guides/storage.md): guide\n"
        "- [Recovery](concepts/recovery.md): restart behavior\n",
        encoding="utf-8",
    )
    premature = run_script(tmp_path, "lint_wiki.py")
    assert premature.returncode == 1
    assert "[UNREACHABLE_FROM_GUIDE] wiki/concepts/recovery.md" in premature.stderr

    write_page(guide, "Overview", source, "See [Recovery](../concepts/recovery.md).")
    validation = run_script(tmp_path, "lint_wiki.py")
    assert validation.returncode == 0, validation.stderr

    marked = run_script(tmp_path, "wiki_queue.py", "mark", "ingested", entry["id"])
    assert marked.returncode == 0, marked.stderr
    remaining = run_script(tmp_path, "wiki_queue.py", "queue")
    assert remaining.returncode == 0, remaining.stderr
    assert [record["id"] for record in json.loads(remaining.stdout)] == [unrelated_url]

    (wiki / "pillars.md").write_text(
        "### 6. Skills\n[Recovery](concepts/recovery.md)\n"
        "### 7. Tools\n[Storage](guides/storage.md)\n",
        encoding="utf-8",
    )
    matches = run_script(tmp_path, "wiki_queue.py", "search", "provenance", "--pillar", "6")
    assert matches.returncode == 0, matches.stderr
    assert matches.stdout.splitlines() == [
        "wiki/concepts/recovery.md\tURL provenance\trestart behavior"
    ]
    indexed = run_script(tmp_path, "wiki_queue.py", "search", "restart behavior")
    assert indexed.stdout == matches.stdout

    empty_pillar = run_script(tmp_path, "wiki_queue.py", "search", "--pillar", "16")
    assert empty_pillar.returncode == 0
    assert empty_pillar.stdout == ""

    bad_limit = run_script(tmp_path, "wiki_queue.py", "search", "provenance", "--limit", "0")
    assert bad_limit.returncode == 2


def test_diff_review_uses_committed_evidence_for_claims_and_recommendations(tmp_path: Path) -> None:
    def git(*args: str) -> None:
        subprocess.run(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.org", *args],
            cwd=tmp_path,
            capture_output=True,
            check=True,
        )

    git("init", "--initial-branch=main")
    source = "raw/reference.md"
    evidence = tmp_path / source
    evidence.parent.mkdir()
    evidence.write_text("The experiment measured 10× throughput.\n", encoding="utf-8")
    direct = "raw/direct.md"
    (tmp_path / direct).write_text("The result applied to cached reads.\n", encoding="utf-8")
    subject = tmp_path / "wiki/concepts/measurement.md"
    gap = "\n" + "Undisturbed prose.\n" * 8
    body = f"Measured 10× throughput (`{direct}`).{gap}We prefer caching.{gap}An observation."
    write_page(subject, "Measurement", source, body)
    git("add", ".")
    git("commit", "-m", "baseline")
    git("update-ref", "refs/remotes/origin/main", "HEAD")

    changed = body.replace("10×", "100×").replace("We prefer", "Teams must use")
    write_page(subject, "Measurement", source, changed.replace("An observation.", "Another note."))
    git("add", "wiki")
    git("commit", "-m", "change claims")
    evidence.write_text("Uncommitted working copy.\n", encoding="utf-8")

    result = run_script(tmp_path, "verify_diff_claims.py")
    assert result.returncode == 0, result.stderr
    assert result.stdout.count("wiki/concepts/measurement.md @@") == 2
    assert "-Measured 10×" in result.stdout
    assert "+Measured 100×" in result.stdout
    assert "+Teams must use caching." in result.stdout
    assert "The experiment measured 10× throughput." in result.stdout
    assert "The result applied to cached reads." in result.stdout
    assert "Another note." not in result.stdout
    assert "Uncommitted working copy." not in result.stdout
