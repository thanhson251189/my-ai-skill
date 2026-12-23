"""Tiện ích và hằng số dùng chung cho các script trong repo-wiki-builder."""

from __future__ import annotations

from functools import lru_cache
import json
import os
import re
import subprocess
import sys
from pathlib import Path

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
    ".gradle", ".dart_tool", "Pods", "DerivedData", "vendor", "obj",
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


def is_within_root(target: Path, root: Path) -> bool:
    """Kiểm tra target nằm bên trong (hoặc trùng) thư mục gốc repo sau khi resolve."""
    try:
        return target.resolve().is_relative_to(root.resolve())
    except OSError:
        return False


def extract_manifest_items(manifest: dict, key: str) -> tuple[list[dict], list[str]]:
    """Trích mảng object từ manifest và trả kèm danh sách lỗi kiểu nếu không hợp lệ."""
    raw = manifest.get(key)
    if raw is None:
        return [], []
    if not isinstance(raw, list):
        return [], [f"trường '{key}' phải là mảng, nhận được {type(raw).__name__}"]
    valid: list[dict] = []
    errors: list[str] = []
    for idx, item in enumerate(raw):
        if isinstance(item, dict):
            valid.append(item)
        else:
            errors.append(f"{key}[{idx}] phải là object, nhận được {type(item).__name__}")
    return valid, errors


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


@lru_cache(maxsize=256)
def _glob_to_regex(pattern: str, is_dir: bool = False) -> re.Pattern[str] | None:
    """Biên dịch POSIX glob sang regex; * và ? không vượt qua dấu /."""
    out = ["^"]
    i = 0
    n = len(pattern)
    while i < n:
        if pattern.startswith("/**/", i):
            out.append("/(?:.*/)?")
            i += 4
        elif pattern.startswith("/**", i) and i + 3 == n:
            out.append("(?:/.*)?")
            i += 3
        elif pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        elif pattern[i] == "[":
            j = i + 1
            if j < n and pattern[j] in ("!", "^"):
                j += 1
            if j < n and pattern[j] == "]":
                j += 1
            while j < n and pattern[j] != "]":
                j += 1
            if j >= n:
                out.append(r"\[")
                i += 1
                continue
            raw_cls = pattern[i + 1 : j]
            neg = raw_cls.startswith(("!", "^"))
            if neg:
                raw_cls = raw_cls[1:]
            escaped_cls = raw_cls.replace("\\", "\\\\")
            if neg:
                out.append(f"[^/{escaped_cls}]")
            else:
                out.append(f"(?!/)[{escaped_cls}]")
            i = j + 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    out.append("/.*$" if is_dir else "$")
    try:
        return re.compile("".join(out))
    except re.error:
        return None


def _normalize_scope_entry(entry: str) -> tuple[str, bool, bool]:
    """Chuẩn hoá entry scope; trả (stripped, is_dir_hint, is_valid_non_root)."""
    raw = entry.replace("\\", "/").strip()
    if not raw or is_abs_path(raw):
        return "", False, False
    norm = re.sub(r"/+", "/", raw)
    is_dir_hint = norm.endswith("/")
    cleaned = norm
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    stripped = cleaned.rstrip("/")
    if stripped in ("", "."):
        return "", is_dir_hint, False
    return stripped, is_dir_hint, True


def glob_pattern_error(entry: str) -> str:
    """Trả thông báo lỗi nếu mẫu glob trong sources không hợp lệ; rỗng nếu ổn."""
    stripped, is_dir_hint, ok = _normalize_scope_entry(entry)
    if not ok or not any(ch in stripped for ch in "*?["):
        return ""
    if _glob_to_regex(stripped, is_dir_hint) is None:
        return "mẫu glob không hợp lệ (kiểm tra khoảng ký tự [...])"
    return ""


def matches_scope(changed_path: str, entry: str) -> bool:
    target = re.sub(r"/+", "/", changed_path.replace("\\", "/").strip())
    while target.startswith("./"):
        target = target[2:]
    target = target.strip("/")
    if not target:
        return False

    raw = entry.replace("\\", "/").strip()
    if not raw or is_abs_path(raw):
        return False
    norm = re.sub(r"/+", "/", raw)
    is_dir_hint = norm.endswith("/")
    cleaned = norm
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    stripped = cleaned.rstrip("/")
    if stripped in ("", "."):
        parts = [p for p in norm.strip("/").split("/") if p]
        return bool(parts) and all(p == "." for p in parts)

    if not any(ch in stripped for ch in "*?["):
        if is_dir_hint:
            return target.startswith(stripped + "/")
        return target == stripped or target.startswith(stripped + "/")

    compiled = _glob_to_regex(stripped, is_dir_hint)
    return bool(compiled and compiled.match(target))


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
