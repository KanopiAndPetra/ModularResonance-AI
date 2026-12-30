"""harness/core.py — shared helpers for the ModularResonance-AI harness.

Every check returns a Result:
    {"ok": bool, "detail": str, "receipt": str}

The receipt is a short, quotable line with the actual numbers. A check that
passes must still produce a receipt — "ok" without evidence is not a receipt.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS_DIR = REPO_ROOT / "harness"
MANIFEST_DIR = HARNESS_DIR / "manifests"


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifests() -> list[dict]:
    """Load every manifest. Missing dir -> empty list (harness still runs)."""
    if not MANIFEST_DIR.exists():
        return []
    out = []
    for p in sorted(MANIFEST_DIR.glob("*.json")):
        try:
            with open(p) as f:
                out.append(json.load(f))
        except Exception as e:  # malformed manifest is itself a finding
            out.append({
                "phase": p.stem,
                "claim": f"<malformed manifest: {e}>",
                "units": None,
                "null": None,
                "checks": [],
                "_manifest_error": str(e),
            })
    return out


def phase_dir(manifest: dict) -> Path:
    return REPO_ROOT / manifest["phase"]


def manifest_path(manifest: dict) -> Path:
    return MANIFEST_DIR / f"{manifest['phase']}.json"


def result(ok: bool, detail: str, receipt: str) -> dict:
    return {"ok": bool(ok), "detail": detail, "receipt": receipt}


def read_csv_rows(path: Path) -> tuple[list[str], list[list[str]]]:
    """Minimal CSV reader -> (header, rows-of-strings). No pandas dependency."""
    import csv as _csv
    with open(path, newline="") as f:
        rdr = _csv.reader(f)
        rows = list(rdr)
    if not rows:
        return [], []
    return rows[0], rows[1:]


def find_column(header: list[str], *candidates: str) -> int | None:
    """Case-insensitive header lookup over candidate names."""
    lower = [h.strip().lower() for h in header]
    for c in candidates:
        if c.lower() in lower:
            return lower.index(c.lower())
    for c in candidates:
        for i, h in enumerate(lower):
            if c.lower() in h:
                return i
    return None


def nonempty_files(paths: list[Path]) -> tuple[list[Path], list[Path]]:
    """Split paths into (exists-and-nonempty, missing-or-empty)."""
    good, bad = [], []
    for p in paths:
        try:
            if p.is_file() and p.stat().st_size > 0:
                good.append(p)
            else:
                bad.append(p)
        except OSError:
            bad.append(p)
    return good, bad


def collect_py_files(phase: Path) -> list[Path]:
    return sorted(phase.rglob("*.py")) if phase.exists() else []


def grep_python(pattern: str, files: list[Path]) -> list[tuple[Path, int, str]]:
    """Return (file, lineno, line) for lines matching a regex."""
    rx = re.compile(pattern)
    hits = []
    for f in files:
        try:
            for i, line in enumerate(open(f, errors="replace"), 1):
                if rx.search(line):
                    hits.append((f, i, line.rstrip()))
        except OSError:
            continue
    return hits


def rel(p: Path) -> str:
    try:
        return str(p.relative_to(REPO_ROOT))
    except ValueError:
        return str(p)

