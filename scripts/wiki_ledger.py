"""Atomic JSON ledger storage shared by the fetch and compilation commands."""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any


def load_state(state_path: Path) -> dict[str, Any]:
    """Load the ledger, or create an empty in-memory ledger for a new repository."""
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"processed": {}}
    if not isinstance(state, dict) or not isinstance(state.get("processed"), dict):
        raise ValueError(f"Invalid ledger in {state_path}: expected a 'processed' mapping")
    return state


@contextmanager
def state_lock(state_path: Path) -> Generator[None]:
    """Serialize writers on a stable lock file next to the replaceable ledger."""
    state_path = state_path.resolve()
    state_path.parent.mkdir(parents=True, exist_ok=True)
    with state_path.with_name(f".{state_path.name}.lock").open("a+b") as lock:
        if sys.platform == "win32":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            yield


@contextmanager
def staged_text(directory: Path, content: str, prefix: str) -> Generator[Path]:
    """Write and sync a complete file before exposing it under its final name."""
    staged_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=directory, prefix=prefix, suffix=".tmp", delete=False
        ) as staged:
            staged_path = Path(staged.name)
            staged.write(content)
            staged.flush()
            os.fsync(staged.fileno())
        yield staged_path
    finally:
        if staged_path is not None:
            staged_path.unlink(missing_ok=True)


def sync_directory(directory: Path) -> None:
    """Persist the directory entry on POSIX after linking or replacing a file."""
    if os.name == "posix":
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def save_state(state_path: Path, state: dict[str, Any]) -> None:
    """Atomically replace the ledger. Hold state_lock across any read-modify-write."""
    state_path = state_path.resolve()
    state_path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    with staged_text(state_path.parent, content, f".{state_path.name}.") as staged_path:
        staged_path.replace(state_path)
        sync_directory(state_path.parent)
