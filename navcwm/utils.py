"""Minimal filesystem and environment-path helpers for NavCWM adapters."""

from __future__ import annotations

import os
from pathlib import Path


def opt_path(value: str | Path | None, env_var: str) -> Path | None:
    """Resolve an optional path from an explicit argument or environment variable."""

    raw = str(value).strip() if value is not None else os.environ.get(env_var, "").strip()
    return Path(raw).expanduser() if raw else None


def chmod_tree_readable(root: Path, file_mode: int = 0o664, dir_mode: int = 0o775) -> None:
    """Apply umask-respecting readable permissions to an output file or directory."""

    mask = os.umask(0o022)
    os.umask(mask)
    fmode = file_mode & ~mask
    dmode = dir_mode & ~mask
    if root.is_file():
        os.chmod(root, fmode)
        return
    for current, dirs, files in os.walk(root):
        cur = Path(current)
        for target, mode in [(cur, dmode), *((cur / d, dmode) for d in dirs), *((cur / f, fmode) for f in files)]:
            try:
                os.chmod(target, mode)
            except OSError:
                pass
