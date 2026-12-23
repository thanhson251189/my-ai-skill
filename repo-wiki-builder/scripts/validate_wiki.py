"""Kiểm chứng sự thật và cấu trúc wiki: manifest, file tồn tại, link và khoảng dòng.

Chạy:  python scripts/validate_wiki.py [REPO_ROOT] [--wiki-dir docs/wiki]
                                       [--only SUBSTR] [--fix] [--strict]"""

from __future__ import annotations

import argparse
import glob
import os
import re
import sys
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    ALLOWED_MODES, ALLOWED_STATUS, BINARY_EXTENSIONS, SKIP_DIRS, SLUG_RE,
    extract_manifest_items, fenced_lines, force_utf8, glob_pattern_error,
    is_abs_path, is_within_root, link_to_repo_file, load_json, module_relpath,
    page_relpath, run_git,
)

HEADING1_RE = re.compile(r"^#\s+\S")
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)*?\1")
LINK_RE = re.compile(r"\[([^\]]+)\]\(<?([^)>\s]+)>?\)")
RANGE_RE = re.compile(r"#L(\d+)(?:-L(\d+))?$")
NO_SOURCE_SUFFIX = BINARY_EXTENSIONS | {".svg"}

AddFn = Callable[[Path, str, str, str], None]


def _load_repo_files(root: Path, wiki_rel: str) -> list[str]:
    rc, out, _err = run_git(root, ["ls-files"])
    if rc == 0 and out.strip():
        return [
            ln.replace("\\", "/") for ln in out.splitlines()
            if ln.strip() and not (wiki_rel and (ln == wiki_rel or ln.startswith(wiki_rel + "/")))
        ]
    found: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        base = Path(dirpath)
        dirnames[:] = [
            d for d in sorted(dirnames)
            if d not in SKIP_DIRS and not (wiki_rel and (base / d).relative_to(root).as_posix() == wiki_rel)
        ]
        found.extend((base / name).relative_to(root).as_posix() for name in sorted(filenames))
    return found


def _escapes_repo_pattern(pattern: str) -> bool:
    """Phát hiện đường dẫn/glob tương đối chứa '..' đi ra ngoài gốc repo."""
    depth = 0
    for part in pattern.replace("\\", "/").split("/"):
        if not part or part == ".":
            continue
        if part == "..":
            depth -= 1
            if depth < 0:
                return True
        else:
            depth += 1
    return False


def _check_sources(meta_path: Path, label: str, sources: object, root: Path, add: AddFn) -> None:
    if sources is None:
        return
    if not isinstance(sources, list):
        add(meta_path, "BAD_MANIFEST", f"{label}: sources phải là mảng", "error")
        return
    for entry in sources:
        if not isinstance(entry, str):
            add(meta_path, "BAD_MANIFEST", f"{label}: phần tử sources phải là chuỗi", "error")
            continue
        norm = entry.replace("\\", "/").strip()
        if not norm:
            add(meta_path, "MISSING_SOURCE", f"{label}: nguồn rỗng", "error")
            continue
        if is_abs_path(norm):
            add(
                meta_path,
                "ABS_SOURCE",
                f"{label}: nguồn '{entry}' là đường dẫn tuyệt đối — chỉ dùng đường dẫn tương đối trong repo",
                "error",
            )
            continue
        if _escapes_repo_pattern(norm):
            add(meta_path, "OUTSIDE_REPO", f"{label}: nguồn '{entry}' trỏ ra ngoài repo", "error")
            continue
        if any(ch in norm for ch in "*?["):
            gerr = glob_pattern_error(norm)
            if gerr:
                add(meta_path, "BAD_SOURCE", f"{label}: nguồn '{entry}' — {gerr}", "error")
                continue
            matches = [Path(p) for p in glob.glob(str(root / norm), recursive=True)]
            outside = [m for m in matches if not is_within_root(m, root)]
            if outside:
                add(meta_path, "OUTSIDE_REPO", f"{label}: nguồn '{entry}' khớp đường dẫn ngoài repo", "error")
            if not matches:
                add(meta_path, "MISSING_SOURCE", f"{label}: nguồn '{entry}' không tồn tại trong repo", "error")
            continue
        pattern = norm.rstrip("/") or "."
        target = root / pattern
        if not is_within_root(target, root):
            add(meta_path, "OUTSIDE_REPO", f"{label}: nguồn '{entry}' trỏ ra ngoài repo", "error")
        elif not target.exists():
            add(meta_path, "MISSING_SOURCE", f"{label}: nguồn '{entry}' không tồn tại trong repo", "error")


def _check_meta(
    meta_path: Path, manifest: dict, modules: list[dict], pages: list[dict],
    mod_map: dict[str, dict], page_map: dict[str, dict], root: Path, add: AddFn,
) -> None:
    raw_root = manifest.get("repo_root")
    if "repo_root" in manifest and raw_root is not None and not isinstance(raw_root, str):
        add(meta_path, "BAD_MANIFEST", "trường 'repo_root' phải là chuỗi", "error")
    elif not raw_root:
        add(meta_path, "NO_REPO_ROOT", "thiếu trường repo_root trong manifest.json", "warn")
    elif is_abs_path(raw_root):
        add(meta_path, "ABS_REPO_ROOT", f"repo_root '{raw_root}' là đường dẫn tuyệt đối — đổi sang '.'", "error")
    elif (root / raw_root).resolve() != root.resolve():
        add(meta_path, "REPO_ROOT_MISMATCH", f"repo_root '{raw_root}' không trỏ tới '{root.name}'", "error")
    repo = manifest.get("repo")
    if repo is not None and not isinstance(repo, dict):
        add(meta_path, "BAD_MANIFEST", "trường 'repo' phải là object", "error")
    if "mode" in manifest and manifest["mode"] is not None:
        raw_mode = manifest["mode"]
        if not isinstance(raw_mode, str):
            add(meta_path, "BAD_MANIFEST", "trường 'mode' phải là chuỗi", "error")
        elif raw_mode not in ALLOWED_MODES:
            add(meta_path, "BAD_MODE", f"mode '{raw_mode}' phải thuộc {sorted(ALLOWED_MODES)}", "error")
    if "locale" in manifest and manifest["locale"] is not None and not isinstance(manifest["locale"], str):
        add(meta_path, "BAD_MANIFEST", "trường 'locale' phải là chuỗi", "error")
    _check_items_meta(meta_path, "module", modules, mod_map, root, add)
    _check_items_meta(meta_path, "page", pages, page_map, root, add)


def _check_items_meta(
    meta_path: Path, kind: str, items: list[dict], by_slug: dict[str, dict], root: Path, add: AddFn,
) -> None:
    str_slugs = [item["slug"] for item in items if isinstance(item.get("slug"), str)]
    if len(set(str_slugs)) != len(str_slugs):
        add(meta_path, "DUP_SLUG", f"slug trùng lặp trong {kind}s[]", "error")
    for item in items:
        raw_slug = item.get("slug")
        if not isinstance(raw_slug, str):
            add(meta_path, "BAD_MANIFEST", f"{kind}: slug phải là chuỗi", "error")
            slug = ""
        else:
            slug = raw_slug
            if not SLUG_RE.match(slug):
                add(meta_path, "SLUG_FORMAT", f"{kind} slug '{slug}' phải dạng kebab-case ASCII", "error")
        if "status" in item and item["status"] is not None:
            raw_status = item["status"]
            if not isinstance(raw_status, str):
                add(meta_path, "BAD_MANIFEST", f"{kind} '{slug}': status phải là chuỗi", "error")
            elif raw_status not in ALLOWED_STATUS:
                add(meta_path, "STATUS", f"{kind} '{slug}': status '{raw_status}' không hợp lệ", "error")
        if kind == "module":
            raw_deps = item.get("depends_on")
            if raw_deps is not None and not isinstance(raw_deps, list):
                add(meta_path, "BAD_MANIFEST", f"module '{slug}': depends_on phải là mảng", "error")
            elif isinstance(raw_deps, list):
                for raw_dep in raw_deps:
                    if not isinstance(raw_dep, str):
                        add(meta_path, "BAD_MANIFEST", f"module '{slug}': phần tử depends_on phải là chuỗi", "error")
                        continue
                    if raw_dep == slug:
                        add(meta_path, "SELF_LINK", f"module '{slug}' tự depends_on chính nó", "error")
                    elif raw_dep not in by_slug:
                        add(meta_path, "UNKNOWN_MODULE", f"module '{slug}' depends_on '{raw_dep}' không tồn tại", "error")
        else:
            if "ordinal" in item and item["ordinal"] is not None:
                ordinal = item["ordinal"]
                if isinstance(ordinal, bool) or not isinstance(ordinal, int):
                    add(meta_path, "BAD_MANIFEST", f"page '{slug}': ordinal phải là số nguyên", "error")
            raw_parent = item.get("parent")
            if "parent" in item and raw_parent is not None and not isinstance(raw_parent, str):
                add(meta_path, "BAD_MANIFEST", f"page '{slug}': parent phải là chuỗi", "error")
                parent = ""
            else:
                parent = raw_parent or ""
            if parent and parent not in by_slug:
                add(meta_path, "PARENT_MISSING", f"page '{slug}' có parent '{parent}' không tồn tại", "error")
            seen, curr = set(), slug
            while curr:
                if curr in seen:
                    add(meta_path, "PARENT_CYCLE", f"vòng lặp parent bắt đầu từ '{slug}'", "error")
                    break
                seen.add(curr)
                curr = str((by_slug.get(curr) or {}).get("parent") or "")
        _check_sources(meta_path, f"{kind} '{slug}'", item.get("sources"), root, add)


def _check_range(page_file: Path, raw: str, target: Path, start: int, end: int, add: AddFn) -> None:
    if start < 1 or end < start:
        add(page_file, "BAD_RANGE", f"'{raw}': khoảng dòng không hợp lệ ({start}-{end})", "error")
        return
    try:
        total = len(target.read_text(encoding="utf-8", errors="replace").splitlines())
    except OSError as exc:
        add(page_file, "READ_FAIL", f"không đọc được {target.name}: {exc}", "error")
        return
    if start > total or end > total:
        add(page_file, "BAD_RANGE", f"'{raw}': file chỉ có {total} dòng", "error")


def _is_pending(raw: str, page_file: Path, wiki: Path, planned_rels: set[str]) -> bool:
    clean = raw.split("#", 1)[0]
    if not clean.endswith(".md"):
        return False
    try:
        rel = (page_file.parent / clean).resolve().relative_to(wiki.resolve()).as_posix()
    except (OSError, ValueError):
        return False
    return rel in planned_rels


def _check_md_file(page_file: Path, root: Path, wiki: Path, planned_rels: set[str], add: AddFn) -> list[str]:
    lines = page_file.read_text(encoding="utf-8", errors="replace").splitlines()
    fenced = fenced_lines(lines)
    h1_count = sum(1 for i, ln in enumerate(lines) if i not in fenced and HEADING1_RE.match(ln))
    if h1_count != 1:
        add(page_file, "H1", f"phải có đúng một heading '# ', thấy {h1_count}", "error")
    broken: list[str] = []
    for i, line in enumerate(lines):
        if i in fenced:
            continue
        for match in LINK_RE.finditer(INLINE_CODE_RE.sub("_", line)):
            raw = match.group(2)
            if raw.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            if raw.startswith("file://"):
                add(page_file, "FILE_SCHEME", f"link '{raw}' dùng file:// — đổi sang đường dẫn tương đối", "error")
                continue
            path_part = raw.split("#", 1)[0]
            if is_abs_path(path_part):
                add(
                    page_file,
                    "ABS_LINK",
                    f"link '{raw}' dùng đường dẫn tuyệt đối — đổi sang đường dẫn tương đối trong repo",
                    "error",
                )
                continue
            target = (page_file.parent / path_part).resolve()
            if not is_within_root(target, root):
                add(page_file, "OUTSIDE_REPO", f"link '{raw}' trỏ ra ngoài repo", "error")
                continue
            if not target.exists():
                if _is_pending(raw, page_file, wiki, planned_rels):
                    add(page_file, "PENDING_PAGE", f"link '{raw}' trỏ tới mục đang planned", "warn")
                else:
                    add(page_file, "BROKEN_LINK", f"link '{raw}' không tồn tại", "error")
                    broken.append(raw)
                continue
            rng = RANGE_RE.search(raw)
            if rng and target.is_file() and target.suffix.lower() not in NO_SOURCE_SUFFIX:
                start = int(rng.group(1))
                _check_range(page_file, raw, target, start, int(rng.group(2) or start), add)
    return broken


def _match_repo_file(path_part: str, repo_files: list[str]) -> list[str]:
    norm = path_part.replace("\\", "/")
    while norm.startswith(("../", "./")):
        norm = norm[3:] if norm.startswith("../") else norm[2:]
    suffix = norm.lstrip("/").lower()
    if suffix:
        by_suffix = [f for f in repo_files if f.lower() == suffix or f.lower().endswith("/" + suffix)]
        if by_suffix:
            return by_suffix
    name = Path(path_part).name.lower()
    return [f for f in repo_files if Path(f).name.lower() == name]


def _apply_fixes(
    broken: list[str], page_file: Path, root: Path, wiki: Path, repo_files: list[str], add: AddFn,
) -> None:
    if not is_within_root(page_file, wiki):
        add(page_file, "OUTSIDE_WIKI", f"không tự sửa '{page_file.name}': nằm ngoài thư mục wiki", "error")
        return
    if not repo_files:
        add(page_file, "FIX_SKIP", "không có danh sách file repo để tự sửa link", "warn")
        return
    original = page_file.read_text(encoding="utf-8", errors="replace")
    lines = original.splitlines()
    fenced = fenced_lines(lines)
    replacements: list[tuple[str, str]] = []
    for raw in dict.fromkeys(broken):
        path_part, sep, fragment = raw.partition("#")
        matches = _match_repo_file(path_part, repo_files)
        if len(matches) != 1:
            add(page_file, "FIX_SKIP", f"không tự sửa '{raw}': khớp {len(matches)} file", "warn")
            continue
        replacements.append((raw, link_to_repo_file(page_file, root, matches[0]) + (f"#{fragment}" if sep else "")))
    if not replacements:
        return
    changed = False
    for idx, line in enumerate(lines):
        if idx in fenced:
            continue
        updated = line
        for old_raw, new_raw in replacements:
            updated = updated.replace(f"](<{old_raw}>)", f"]({new_raw})").replace(f"]({old_raw})", f"]({new_raw})")
        if updated != line:
            lines[idx] = updated
            changed = True
    if changed:
        page_file.write_text("\n".join(lines) + ("\n" if original.endswith("\n") else ""), encoding="utf-8")
        print(f"đã sửa link: {page_file.relative_to(root).as_posix()}")


def _collect_entries(
    modules: list[dict], pages: list[dict], page_map: dict[str, dict],
) -> tuple[list[tuple[str, str, str]], dict[str, str], set[str]]:
    expected: dict[str, str] = {}
    planned_rels: set[str] = set()
    entries: list[tuple[str, str, str]] = [("architecture", "ARCHITECTURE.md", "done")]
    for mod in modules:
        slug, status = str(mod.get("slug") or ""), str(mod.get("status") or "done")
        rel = module_relpath(slug)
        expected[f"module:{slug}"] = rel
        if status == "planned":
            planned_rels.add(rel)
        entries.append((slug, rel, status))
    for page in pages:
        slug, status = str(page.get("slug") or ""), str(page.get("status") or "done")
        rel = page_relpath(page, page_map)
        expected[f"page:{slug}"] = rel
        if status == "planned":
            planned_rels.add(rel)
        entries.append((slug, rel, status))
    return entries, expected, planned_rels


def _check_global(wiki: Path, expected: dict[str, str], add: AddFn) -> None:
    known = set(expected.values())
    for subdir in ("modules", "pages"):
        base = wiki / subdir
        if base.is_dir():
            for md in sorted(base.rglob("*.md")):
                rel = md.relative_to(wiki).as_posix()
                if rel not in known:
                    add(md, "ORPHAN_FILE", f"file '{rel}' không được khai báo trong manifest.json", "warn")
    summary = wiki / "SUMMARY.md"
    if not summary.is_file():
        add(summary, "NO_SUMMARY", "thiếu SUMMARY.md — chạy scripts/sync_index.py", "error")
        return
    body = summary.read_text(encoding="utf-8", errors="replace")
    if "](ARCHITECTURE.md)" not in body:
        add(summary, "SUMMARY_MISSING", "SUMMARY.md thiếu liên kết ARCHITECTURE.md", "warn")
    for slug, rel in expected.items():
        if f"]({rel})" not in body:
            add(summary, "SUMMARY_MISSING", f"SUMMARY.md thiếu liên kết tới '{slug}'", "warn")


def _print_report(
    issues: dict[str, list[tuple[str, str, str]]], counts: dict[str, int],
    checked: int, planned: int, only: str, strict: bool,
) -> int:
    order = {"error": 0, "warn": 1}
    for key in sorted(issues, key=lambda k: (min(order[lvl] for _, lvl, _ in issues[k]), k)):
        print(f"\n{key}")
        for code, level, message in sorted(issues[key], key=lambda it: (order[it[1]], it[0])):
            print(f"  {level.upper():5} {code:18} {message}")
    total_err = sum(1 for items in issues.values() for _, lvl, _ in items if lvl == "error")
    total_warn = sum(1 for items in issues.values() for _, lvl, _ in items if lvl == "warn")
    scope = f" (--only {only})" if only else ""
    print(f"\nTỔNG{scope}: {checked} file đã kiểm ({planned} planned) · {total_err} lỗi · {total_warn} cảnh báo")
    if counts:
        print("mã: " + "  ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return 1 if (total_err or (strict and total_warn)) else 0


def validate(root: Path, wiki: Path, only: str, do_fix: bool, strict: bool) -> int:
    meta_path = wiki / "_meta" / "manifest.json"
    manifest, err = load_json(meta_path)
    if err or manifest is None:
        print(f"LỖI: {err}", file=sys.stderr)
        return 2

    issues: dict[str, list[tuple[str, str, str]]] = {}
    counts: dict[str, int] = {}

    def add(path: Path, code: str, message: str, level: str = "error") -> None:
        counts[code] = counts.get(code, 0) + 1
        key = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix()
        issues.setdefault(key, []).append((code, level, message))

    modules, mod_errs = extract_manifest_items(manifest, "modules")
    pages, page_errs = extract_manifest_items(manifest, "pages")
    for msg in (*mod_errs, *page_errs):
        add(meta_path, "BAD_MANIFEST", msg, "error")
    mod_map = {m["slug"]: m for m in modules if isinstance(m.get("slug"), str)}
    page_map = {p["slug"]: p for p in pages if isinstance(p.get("slug"), str)}
    if not only:
        _check_meta(meta_path, manifest, modules, pages, mod_map, page_map, root, add)

    entries, expected, planned_rels = _collect_entries(modules, pages, page_map)
    wiki_rel = wiki.relative_to(root).as_posix() if wiki.is_relative_to(root) else ""
    repo_files = _load_repo_files(root, wiki_rel) if do_fix else []
    checked = planned = matched = 0

    for slug, rel, status in entries:
        if only and only not in slug and only not in rel:
            continue
        matched += 1
        target = wiki / rel
        if not is_within_root(target, wiki):
            add(meta_path, "OUTSIDE_WIKI", f"mục '{slug}' sinh đường dẫn '{rel}' nằm ngoài thư mục wiki", "error")
            continue
        if not target.is_file():
            if status == "planned":
                planned += 1
            else:
                code = "MISSING_ARCH" if rel == "ARCHITECTURE.md" else "MISSING_FILE"
                add(target, code, f"'{slug}' (status={status}) thiếu file {rel}", "error")
            continue
        checked += 1
        broken = _check_md_file(target, root, wiki, planned_rels, add)
        if do_fix and broken:
            _apply_fixes(broken, target, root, wiki, repo_files, add)

    if only and matched == 0:
        add(meta_path, "ONLY_NO_MATCH", f"không có mục nào khớp --only '{only}'", "error")
    elif not only:
        _check_global(wiki, expected, add)
    return _print_report(issues, counts, checked, planned, only, strict)


def main(argv: list[str] | None = None) -> int:
    force_utf8()
    parser = argparse.ArgumentParser(description="Kiểm chứng cấu trúc và link của repo wiki.")
    parser.add_argument("repo_root", nargs="?", default=".")
    parser.add_argument("--wiki-dir", default="docs/wiki")
    parser.add_argument("--only", default="", help="Chỉ kiểm mục có slug hoặc đường dẫn chứa chuỗi này")
    parser.add_argument("--fix", action="store_true", help="Tự sửa link chết khi khớp duy nhất 1 file")
    parser.add_argument("--strict", action="store_true", help="Coi cảnh báo là lỗi")
    ns = parser.parse_args(argv)

    root = Path(ns.repo_root).expanduser().resolve()
    wiki = root / ns.wiki_dir
    if not wiki.is_dir():
        print(f"LỖI: không tìm thấy {wiki}", file=sys.stderr)
        return 2
    return validate(root, wiki, ns.only, ns.fix, ns.strict)


if __name__ == "__main__":
    raise SystemExit(main())
