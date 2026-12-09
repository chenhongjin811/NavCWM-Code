"""Open-source release hygiene gate: fails if internal paths, tokens, or secrets leak."""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

SCAN_DIRS = ("navcwm", "scripts", "docs", "tests")
SCAN_FILES = ("README.md", "LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md", "pyproject.toml")

SKIP_DIR_NAMES = {"__pycache__", ".pytest_cache", "runs", "demo_run", "out", "vendor", "assets"}
SKIP_FILE_NAMES = {"test_hygiene.py"}
TEXT_SUFFIXES = {
    ".py", ".js", ".mjs", ".css", ".html", ".json", ".yaml", ".yml",
    ".md", ".sh", ".toml", ".csv", ".txt", "",
}

FORBIDDEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("hardcoded Unix home path", re.compile(r"/(?:home|Users)/[a-zA-Z0-9._-]+/")),
    ("hardcoded hf-mirror", re.compile(r"hf-mirror\.com")),
    ("hardcoded OpenAI/Google key", re.compile(r"\b(?:sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,})\b")),
    ("hardcoded GitHub/HF token", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,})\b")),
)


def _iter_tracked_files() -> list[Path]:
    files: list[Path] = []
    for name in SCAN_FILES:
        p = REPO_ROOT / name
        if p.is_file():
            files.append(p)
    for dname in SCAN_DIRS:
        root = REPO_ROOT / dname
        if not root.is_dir():
            continue
        for p in root.rglob("*"):
            if not p.is_file() or p.name in SKIP_FILE_NAMES:
                continue
            if any(part in SKIP_DIR_NAMES for part in p.parts):
                continue
            if p.suffix.lower() not in TEXT_SUFFIXES and not p.name.startswith("Dockerfile"):
                continue
            files.append(p)
    return sorted(files)


def test_zero_internal_paths_or_secrets() -> None:
    hits: list[str] = []
    for path in _iter_tracked_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for label, pat in FORBIDDEN_PATTERNS:
            for match in pat.finditer(text):
                line_no = text.count("\n", 0, match.start()) + 1
                hits.append(f"{path.relative_to(REPO_ROOT)}:{line_no} [{label}] -> {match.group(0)!r}")
    assert not hits, "Forbidden internal leaks found:\n" + "\n".join(hits)
