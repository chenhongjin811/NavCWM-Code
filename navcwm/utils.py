"""Shared filesystem, hashing, atomic-publish, and media utilities.

All atomic writes explicitly apply umask-respecting permissions so files and
directories created via ``tempfile`` never end up locked to ``0600``/``0700``
across multi-user or container mounts.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import time
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _current_umask() -> int:
    mask = os.umask(0o022)
    os.umask(mask)
    return mask


def chmod_tree_readable(root: Path, file_mode: int = 0o664, dir_mode: int = 0o775) -> None:
    """Apply umask-respecting readable permissions to a published tree."""

    mask = _current_umask()
    fmode = file_mode & ~mask
    dmode = dir_mode & ~mask
    if root.is_file():
        os.chmod(root, fmode)
        return
    for current, dirs, files in os.walk(root):
        cur = Path(current)
        try:
            os.chmod(cur, dmode)
        except OSError:
            pass
        for name in dirs:
            try:
                os.chmod(cur / name, dmode)
            except OSError:
                pass
        for name in files:
            try:
                os.chmod(cur / name, fmode)
            except OSError:
                pass


def atomic_write_bytes(path: str | Path, data: bytes, *, mode: int = 0o664) -> Path:
    """Atomically write bytes with umask-respecting permissions and clean temp cleanup."""

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, mode & ~_current_umask())
        os.replace(tmp_path, target)
    except BaseException:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return target


def atomic_write_text(path: str | Path, text: str, *, encoding: str = "utf-8") -> Path:
    return atomic_write_bytes(path, text.encode(encoding))


def atomic_write_json(path: str | Path, payload: Any, *, indent: int = 2) -> Path:
    text = json.dumps(payload, indent=indent, ensure_ascii=False, allow_nan=False) + "\n"
    return atomic_write_text(path, text)


def atomic_publish_dir(staging_dir: Path, destination: Path) -> Path:
    """Atomically publish a staged directory with readable permissions."""

    chmod_tree_readable(staging_dir)
    destination.parent.mkdir(parents=True, exist_ok=True)
    os.replace(staging_dir, destination)
    return destination


def resolve_ffmpeg() -> str:
    """Resolve an ``ffmpeg`` executable via env var, PATH, or ``imageio_ffmpeg``."""

    for candidate in (
        os.environ.get("NAVCWM_FFMPEG"),
        shutil.which("ffmpeg"),
    ):
        if candidate and Path(candidate).is_file():
            return str(candidate)
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).is_file():
            return str(exe)
    except Exception:
        pass
    raise FileNotFoundError(
        "ffmpeg not found. Install ffmpeg on PATH, set NAVCWM_FFMPEG, or install imageio-ffmpeg."
    )


def resolve_ffprobe() -> str | None:
    """Resolve ``ffprobe`` via env var, sibling of ``ffmpeg``, or PATH (returns None if absent)."""

    for candidate in (
        os.environ.get("NAVCWM_FFPROBE"),
        shutil.which("ffprobe"),
    ):
        if candidate and Path(candidate).is_file():
            return str(candidate)
    try:
        ff = Path(resolve_ffmpeg())
        sib = ff.with_name("ffprobe")
        if sib.is_file():
            return str(sib)
    except FileNotFoundError:
        pass
    return None
