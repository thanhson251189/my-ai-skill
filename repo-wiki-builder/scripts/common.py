"""Tiện ích và hằng số dùng chung cho các script trong repo-wiki-builder."""

from __future__ import annotations

import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_STATUS = {"planned", "done", "stale"}
ALLOWED_MODES = {"lite", "full"}
FENCE_OPEN_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
FENCE_CLOSE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})\s*$")
ABS_WIN_RE = re.compile(r"^[A-Za-z]:[\\/]")

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", "node_modules", "bower_components",
    "dist", "build", "out", "target", "coverage", ".next", ".nuxt", ".cache",
    ".venv", "venv", "env", "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache",
    ".gradle", ".dart_tool", "Pods", "DerivedData", "vendor", "bin", "obj",
    ".terraform", ".serverless", "webroot_cache", ".qoder", ".claude", ".cursor", ".codex", ".aider",
}

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".ico", ".tiff", ".tif", ".psd",
    ".rar", ".zip", ".7z", ".tar", ".gz", ".bz2", ".xz", ".tgz", ".whl",
    ".exe", ".dll", ".so", ".dylib", ".a", ".lib", ".o", ".obj", ".bin", ".pdb",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".mp3", ".mp4", ".wav", ".flac", ".ogg", ".avi", ".mov", ".mkv", ".webm",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".sqlite", ".sqlite3", ".db", ".db-wal", ".db-shm",
    ".pyc", ".pyo", ".pyd", ".class", ".jar", ".war", ".wasm", ".parquet", ".pickle", ".pkl",
}


def force_utf8() -> None:
    """Ép stdout/stderr sang UTF-8 để console Windows không lỗi tiếng Việt."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def load_json(path: Path) -> tuple[dict | None, str]:
    if not path.is_file():
        return None, f"thiếu file {path}"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"không đọc được JSON {path}: {exc}"
    if not isinstance(data, dict):
        return None, f"file JSON gốc phải là object: {path}"
    return data, ""


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_git(root: Path, args: list[str]) -> tuple[int, str, str]:
    try:
        done = subprocess.run(
            ["git", "--no-pager", "-C", str(root), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 2, "", str(exc)
    return done.returncode, done.stdout, done.stderr


def is_abs_path(recorded: str) -> bool:
    """Nhận diện đường dẫn tuyệt đối cả POSIX lẫn Windows, bất kể OS đang chạy."""
    return (
        Path(recorded).is_absolute()
        or recorded.startswith(("/", "\\"))
        or bool(ABS_WIN_RE.match(recorded))
    )


def module_relpath(slug: str) -> str:
    return f"modules/{slug}.md"


def page_relpath(page: dict, by_slug: dict[str, dict]) -> str:
    """Suy đường dẫn pages/<cha>/.../<slug>.md từ parent, chặn vòng lặp bằng seen."""
    chain: list[str] = []
    seen: set[str] = set()
    current: dict | None = page
    while current is not None:
        slug = str(current.get("slug") or "")
        if not slug or slug in seen:
            break
        seen.add(slug)
        chain.insert(0, slug)
        parent = str(current.get("parent") or "")
        current = by_slug.get(parent) if parent else None
    if not chain:
        return "pages/untitled.md"
    return "/".join(["pages", *chain[:-1], f"{chain[-1]}.md"])


def link_to_repo_file(from_file: Path, repo_root: Path, repo_rel: str) -> str:
    """Tạo đường dẫn tương đối từ file wiki tới file trong repo."""
    target = repo_root.resolve() / repo_rel
    base = from_file.parent.resolve()
    try:
        return os.path.relpath(target, base).replace("\\", "/")
    except ValueError:
        return target.as_posix()


def matches_scope(changed_path: str, entry: str) -> bool:
    norm = entry.replace("\\", "/")
    stripped = norm.rstrip("/")
    if not stripped:
        return False
    if changed_path == stripped:
        return True
    has_glob = any(ch in stripped for ch in "*?[")
    if norm.endswith("/") or (not has_glob and changed_path.startswith(stripped + "/")):
        return changed_path.startswith(stripped + "/")
    return fnmatch.fnmatch(changed_path, norm) or PurePosixPath(changed_path).match(norm)


def fenced_lines(lines: list[str]) -> set[int]:
    """Tập chỉ số dòng nằm trong khối code fence (``` hoặc ~~~) cùng ký tự/độ dài."""
    fenced: set[int] = set()
    marker = ""
    for idx, line in enumerate(lines):
        if not marker:
            match = FENCE_OPEN_RE.match(line)
            if match:
                marker = match.group(1)
                fenced.add(idx)
            continue
        fenced.add(idx)
        match = FENCE_CLOSE_RE.match(line)
        if match and match.group(1)[0] == marker[0] and len(match.group(1)) >= len(marker):
            marker = ""
    return fenced
