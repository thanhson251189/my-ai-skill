"""Quét nhanh cấu trúc repo: git, ngôn ngữ, thư mục, manifest, điểm vào, test, CI.

Chạy:  python scripts/scan_repo.py [REPO_ROOT] [--wiki-dir docs/wiki] [--out FILE]"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import BINARY_EXTENSIONS, SKIP_DIRS, force_utf8, run_git, save_json  # noqa: E402

MANIFESTS = {
    "package.json", "pyproject.toml", "setup.py", "requirements.txt", "Cargo.toml",
    "go.mod", "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle",
    "settings.gradle.kts", "Gemfile", "composer.json", "pubspec.yaml", "Package.swift",
    "mix.exs", "CMakeLists.txt", "Makefile", "justfile", "meson.build", "deno.json",
}
ENTRY_NAMES = ("main", "index", "app", "server", "cli", "run", "bootstrap", "program", "application")
ENTRY_FILES = {"main.go", "manage.py", "Program.cs", "main.swift", "Main.java", "cmd_main.py"}
ENTRY_SUFFIXES = ("Application.kt", "Application.java", "Application.swift")
ENTRY_DIRS = {"cmd", "src", "app", "apps", "bin", "packages", "crates", "tools", "lib"}
TEST_MARKERS = {"test", "tests", "spec", "specs", "__tests__", "itests"}
CI_FILES = {".gitlab-ci.yml", "Jenkinsfile"}
MAX_SCAN_LINES = 4000
BIG_FILE_LINES = 400
BINARY_SNIFF_BYTES = 8192
MAX_FILE_BYTES = 2_000_000


def _git_output(root: Path, args: list[str]) -> str | None:
    rc, out, _err = run_git(root, args)
    return out.strip() if rc == 0 else None


def _git_info(root: Path) -> dict[str, object] | None:
    head = _git_output(root, ["rev-parse", "HEAD"])
    if head is None:
        return None
    status = _git_output(root, ["status", "--porcelain"]) or ""
    count = _git_output(root, ["rev-list", "--count", "HEAD"])
    return {
        "branch": _git_output(root, ["rev-parse", "--abbrev-ref", "HEAD"]) or "",
        "head": head,
        "dirty": bool(status.strip()),
        "changed_paths": [ln[3:].split(" -> ")[-1] for ln in status.splitlines() if ln.strip()][:200],
        "commit_count": int(count) if count and count.isdigit() else None,
    }


def _is_binary(path: Path) -> bool:
    if path.suffix.lower() in BINARY_EXTENSIONS:
        return True
    try:
        with path.open("rb") as fh:
            return b"\x00" in fh.read(BINARY_SNIFF_BYTES)
    except OSError:
        return True


def _count_lines(path: Path) -> tuple[int, bool] | None:
    lines = 0
    try:
        with path.open("rb") as fh:
            for i, _chunk in enumerate(fh):
                if i >= MAX_SCAN_LINES:
                    return MAX_SCAN_LINES, True
                lines += 1
    except OSError:
        return None
    return lines, False


def _is_entry_candidate(path: Path, rel_parts: tuple[str, ...]) -> bool:
    if path.name in ENTRY_FILES or path.name.endswith(ENTRY_SUFFIXES):
        return True
    return len(rel_parts) >= 2 and rel_parts[0] in ENTRY_DIRS and path.stem.lower() in ENTRY_NAMES


def _prune_dirs(root: Path, dirpath: str, dirnames: list[str], wiki_rel: str) -> None:
    base = Path(dirpath)
    kept: list[str] = []
    for name in sorted(dirnames):
        if name in SKIP_DIRS:
            continue
        rel = (base / name).relative_to(root).as_posix()
        if wiki_rel and rel == wiki_rel:
            continue
        kept.append(name)
    dirnames[:] = kept


def _record_file(
    path: Path, root: Path, counted: tuple[int, bool], state: dict[str, object],
) -> None:
    real_lines, capped = counted
    rel_parts = path.relative_to(root).parts
    rel = path.relative_to(root).as_posix()
    state["file_count"] = int(state["file_count"]) + 1
    state["total_lines"] = int(state["total_lines"]) + real_lines

    if path.name in MANIFESTS:
        state["manifests"].append(rel)
    if rel.startswith((".github/workflows/", ".circleci/")) or path.name in CI_FILES:
        state["ci_files"].append(rel)
    for idx, part in enumerate(rel_parts[:-1]):
        if part.lower() in TEST_MARKERS:
            state["test_dirs"].add("/".join(rel_parts[: idx + 1]))
            break

    ext = path.suffix.lower() or "(no ext)"
    lang = state["languages"].setdefault(ext, {"files": 0, "lines": 0})
    lang["files"] += 1
    lang["lines"] += real_lines
    if len(rel_parts) > 1:
        top = state["top_dirs"].setdefault(rel_parts[0], {"files": 0, "lines": 0})
        top["files"] += 1
        top["lines"] += real_lines
    if capped or real_lines >= BIG_FILE_LINES:
        state["big_files"].append({"path": rel, "lines": real_lines, "capped": capped})
    if _is_entry_candidate(path, rel_parts):
        state["entries"].append(rel)


def _iter_repo_files(root: Path, wiki_rel: str) -> list[Path]:
    rc, out, _err = run_git(root, ["ls-files", "-z", "--cached", "--others", "--exclude-standard"])
    if rc == 0:
        rels: set[str] = set()
        for raw in out.split("\0"):
            rel = raw.replace("\\", "/").strip()
            if not rel or (wiki_rel and (rel == wiki_rel or rel.startswith(wiki_rel + "/"))):
                continue
            if any(part in SKIP_DIRS for part in rel.split("/")[:-1]):
                continue
            rels.add(rel)
        return [root / rel for rel in sorted(rels)]
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        _prune_dirs(root, dirpath, dirnames, wiki_rel)
        base = Path(dirpath)
        found.extend(base / name for name in sorted(filenames))
    return found


def read_profile(root: Path, wiki_dir: str = "docs/wiki") -> dict[str, object]:
    state: dict[str, object] = {
        "languages": {}, "top_dirs": {}, "manifests": [], "entries": [],
        "test_dirs": set(), "big_files": [], "ci_files": [],
        "file_count": 0, "total_lines": 0, "binary_skipped": 0,
    }
    wiki_rel = Path(wiki_dir).as_posix().strip("/")

    for path in _iter_repo_files(root, wiki_rel):
        try:
            if not path.is_file() or path.stat().st_size > MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        if _is_binary(path):
            state["binary_skipped"] = int(state["binary_skipped"]) + 1
            continue
        counted = _count_lines(path)
        if counted is not None:
            _record_file(path, root, counted, state)

    big_files = sorted(state["big_files"], key=lambda item: -int(item["lines"]))
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "repo_root": ".",
        "repo_name": root.name,
        "git": _git_info(root),
        "file_count": state["file_count"],
        "binary_skipped": state["binary_skipped"],
        "scanned_line_count": state["total_lines"],
        "languages": sorted(
            ({"ext": k, **v} for k, v in state["languages"].items()), key=lambda x: -x["lines"],
        )[:20],
        "top_dirs": sorted(
            ({"path": k, **v} for k, v in state["top_dirs"].items()), key=lambda x: -x["lines"],
        )[:25],
        "manifests": sorted(state["manifests"])[:40],
        "entry_candidates": sorted(state["entries"])[:40],
        "test_dirs": sorted(state["test_dirs"])[:40],
        "ci_files": sorted(state["ci_files"])[:20],
        "large_files": big_files[:25],
    }


def print_summary(profile: dict[str, object]) -> None:
    git = profile["git"]
    print(f"# Repo profile: {profile['repo_name']}")
    if isinstance(git, dict):
        print(f"git: branch={git['branch']} head={str(git['head'])[:12]} dirty={git['dirty']} commits={git['commit_count']}")
    else:
        print("git: không phải repo git (hoặc thiếu lệnh git)")
    skipped = int(profile.get("binary_skipped") or 0)
    skip_note = f" (bỏ qua {skipped} file nhị phân)" if skipped else ""
    print(f"files={profile['file_count']} lines(max {MAX_SCAN_LINES}/file)={profile['scanned_line_count']}{skip_note}")
    langs = ", ".join(f"{x['ext']}:{x['files']}f/{x['lines']}L" for x in profile["languages"][:8])
    print(f"languages: {langs}")
    dirs = ", ".join(f"{x['path']}/:{x['files']}f" for x in profile["top_dirs"][:10])
    print(f"top dirs: {dirs}")
    print(f"manifests: {', '.join(profile['manifests'][:8]) or '(không thấy)'}")
    print(f"entries: {', '.join(profile['entry_candidates'][:8]) or '(không thấy)'}")
    print(f"tests: {', '.join(profile['test_dirs'][:6]) or '(không thấy)'}  ci: {', '.join(profile['ci_files'][:4]) or '(không)'}")
    print(f"files >= {BIG_FILE_LINES} dòng: {len(profile['large_files'])}")


def main(argv: list[str] | None = None) -> int:
    force_utf8()
    parser = argparse.ArgumentParser(description="Quét cấu trúc repo cho repo-wiki-builder.")
    parser.add_argument("repo_root", nargs="?", default=".", help="Thư mục gốc repo (mặc định: .)")
    parser.add_argument("--wiki-dir", default="docs/wiki", help="Bỏ qua thư mục wiki này khi quét lại")
    parser.add_argument("--out", default="", help="Ghi JSON vào đường dẫn này nếu cần")
    ns = parser.parse_args(argv)

    root = Path(ns.repo_root).expanduser().resolve()
    if not root.is_dir():
        print(f"LỖI: không tìm thấy thư mục {root}", file=sys.stderr)
        return 2
    profile = read_profile(root, ns.wiki_dir)
    print_summary(profile)
    if ns.out:
        out = Path(ns.out).expanduser()
        save_json(out, profile)
        print(f"Đã ghi {out.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
