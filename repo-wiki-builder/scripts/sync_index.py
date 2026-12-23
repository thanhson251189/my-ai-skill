"""Sinh lại docs/wiki/SUMMARY.md từ _meta/manifest.json.

Chạy:  python scripts/sync_index.py [REPO_ROOT] [--wiki-dir docs/wiki]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import extract_manifest_items, force_utf8, load_json, module_relpath, page_relpath  # noqa: E402

I18N: dict[str, dict[str, str]] = {
    "vi": {
        "arch": "Kiến trúc tổng quan",
        "status": "Chế độ: `{mode}` · Modules: {mod_done}/{mod_total} · Pages: {page_done}/{page_total}.",
        "status_lite": "Chế độ: `{mode}` · Modules: {mod_done}/{mod_total}.",
        "modules": "Modules",
        "pages": "Pages",
        "updated": "Tự sinh bằng `scripts/sync_index.py` — không sửa tay.",
    },
    "en": {
        "arch": "Architecture Overview",
        "status": "Mode: `{mode}` · Modules: {mod_done}/{mod_total} · Pages: {page_done}/{page_total}.",
        "status_lite": "Mode: `{mode}` · Modules: {mod_done}/{mod_total}.",
        "modules": "Modules",
        "pages": "Pages",
        "updated": "Generated via `scripts/sync_index.py` — do not edit manually.",
    },
}


def _labels_for(locale: str) -> dict[str, str]:
    return I18N["vi"] if locale.lower().startswith("vi") else I18N["en"]


def _status_tag(item: dict) -> str:
    status = str(item.get("status") or "done")
    return "" if status == "done" else f" — _{status}_"


def _safe_ordinal(page: dict) -> int:
    raw = page.get("ordinal", 0)
    if isinstance(raw, bool):
        return 0
    if isinstance(raw, int):
        return raw
    try:
        return int(raw)
    except (TypeError, ValueError):
        return 0


def _group_pages(pages: list[dict]) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for page in pages:
        grouped.setdefault(str(page.get("parent") or ""), []).append(page)
    for items in grouped.values():
        items.sort(key=lambda p: (_safe_ordinal(p), str(p.get("slug") or "")))
    return grouped


def _count_status(items: list[dict]) -> tuple[int, int]:
    done = sum(1 for item in items if item.get("status", "done") == "done")
    return done, len(items)


def _render_pages(pages: list[dict]) -> list[str]:
    by_slug = {str(p.get("slug")): p for p in pages}
    children = _group_pages(pages)
    visited: set[str] = set()
    lines: list[str] = []

    def walk(parent: str, depth: int) -> None:
        for page in children.get(parent, []):
            slug = str(page.get("slug") or "")
            if not slug or slug in visited:
                continue
            visited.add(slug)
            rel = page_relpath(page, by_slug)
            lines.append(f"{'  ' * depth}- [{page.get('title') or slug}]({rel}){_status_tag(page)}")
            walk(slug, depth + 1)

    walk("", 0)
    return lines


def build_summary(manifest: dict, repo_name: str) -> str:
    labels = _labels_for(str(manifest.get("locale") or "vi"))
    mode = str(manifest.get("mode") or "lite")
    modules = manifest.get("modules") or []
    pages = manifest.get("pages") or []
    mod_done, mod_total = _count_status(modules)
    page_done, page_total = _count_status(pages)

    status_key = "status" if pages else "status_lite"
    status_line = labels[status_key].format(
        mode=mode, mod_done=mod_done, mod_total=mod_total,
        page_done=page_done, page_total=page_total,
    )
    lines = [
        f"# {repo_name} — Repo Wiki", "", f"_{status_line}_", "",
        f"- [{labels['arch']}](ARCHITECTURE.md)",
    ]
    if modules:
        lines += ["", f"## {labels['modules']}", ""]
        for mod in modules:
            slug = str(mod.get("slug") or "")
            summary = str(mod.get("summary") or "").strip()
            suffix = f" — {summary}" if summary else ""
            lines.append(f"- [{mod.get('title') or slug}]({module_relpath(slug)}){_status_tag(mod)}{suffix}")
    if pages:
        lines += ["", f"## {labels['pages']}", "", *_render_pages(pages)]
    lines += ["", f"_{labels['updated']}_", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    force_utf8()
    parser = argparse.ArgumentParser(description="Sinh lại SUMMARY.md từ _meta/manifest.json.")
    parser.add_argument("repo_root", nargs="?", default=".")
    parser.add_argument("--wiki-dir", default="docs/wiki")
    ns = parser.parse_args(argv)

    root = Path(ns.repo_root).expanduser().resolve()
    wiki = root / ns.wiki_dir
    manifest, err = load_json(wiki / "_meta" / "manifest.json")
    if err or manifest is None:
        print(f"LỖI: {err}", file=sys.stderr)
        return 2

    modules, mod_errs = extract_manifest_items(manifest, "modules")
    pages, page_errs = extract_manifest_items(manifest, "pages")
    errors = [*mod_errs, *page_errs]
    repo = manifest.get("repo")
    if repo is not None and not isinstance(repo, dict):
        errors.append(f"trường 'repo' phải là object, nhận được {type(repo).__name__}")
    if errors:
        for msg in errors:
            print(f"LỖI: {msg}", file=sys.stderr)
        return 2

    repo_name = str((repo or {}).get("name") or root.name)
    out = wiki / "SUMMARY.md"
    out.write_text(build_summary(manifest, repo_name), encoding="utf-8")
    print(f"OK: {out.relative_to(root).as_posix()} ({len(modules)} modules, {len(pages)} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
