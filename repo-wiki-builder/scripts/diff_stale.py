"""Đối chiếu git diff từ baseline_commit với modules/pages trong _meta/manifest.json.

Chạy:  python scripts/diff_stale.py [REPO_ROOT] [--wiki-dir docs/wiki] [--since COMMIT] [--working] [--apply] [--set-baseline]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import SKIP_DIRS, force_utf8, load_json, matches_scope, run_git, save_json  # noqa: E402


def _parse_name_status(output: str) -> dict[str, set[str]]:
    changed: set[str] = set()
    added_or_mod: set[str] = set()
    deleted: set[str] = set()
    for line in output.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        code = parts[0].strip()
        if code.startswith("R") and len(parts) >= 3:
            old_p, new_p = parts[1].replace("\\", "/"), parts[2].replace("\\", "/")
            changed.update((old_p, new_p))
            deleted.add(old_p)
            added_or_mod.add(new_p)
        elif code.startswith("C") and len(parts) >= 3:
            old_p, new_p = parts[1].replace("\\", "/"), parts[2].replace("\\", "/")
            changed.update((old_p, new_p))
            added_or_mod.add(new_p)
        elif code == "D" and len(parts) >= 2:
            path = parts[1].replace("\\", "/")
            changed.add(path)
            deleted.add(path)
        elif len(parts) >= 2:
            path = parts[1].replace("\\", "/")
            changed.add(path)
            added_or_mod.add(path)
    return {"changed": changed, "added_or_mod": added_or_mod, "deleted": deleted}


def _match_items(
    items: list[dict], diff: dict[str, set[str]],
) -> tuple[list[tuple[dict, list[str], list[str]]], set[str]]:
    hits: list[tuple[dict, list[str], list[str]]] = []
    covered: set[str] = set()
    for item in items:
        sources = [str(s).replace("\\", "/") for s in (item.get("sources") or [])]
        matched = sorted(p for p in diff["changed"] if any(matches_scope(p, src) for src in sources))
        gone = sorted(p for p in diff["deleted"] if any(matches_scope(p, src) for src in sources))
        if matched:
            hits.append((item, matched, gone))
            covered.update(matched)
    return hits, covered


def _is_ignored(path: str, wiki_rel: str) -> bool:
    if wiki_rel and (path == wiki_rel or path.startswith(wiki_rel + "/")):
        return True
    return any(part in SKIP_DIRS for part in PurePosixPath(path).parts[:-1])


def _print_section(title: str, hits: list[tuple[dict, list[str], list[str]]]) -> None:
    print(f"\n## {title} ({len(hits)})")
    if not hits:
        print("(không có)")
        return
    for item, matched, gone in hits:
        suffix = f" [ĐÃ XOÁ: {', '.join(gone)}]" if gone else ""
        print(f"- {item.get('slug')} (status={item.get('status', 'done')}): {', '.join(matched)}{suffix}")


def _collect_diff(
    root: Path, baseline: str, working: bool,
) -> tuple[int, dict[str, set[str]], str, bool]:
    args = ["diff", "--name-status", baseline if working else f"{baseline}..HEAD"]
    rc, out, stderr = run_git(root, args)
    if rc != 0:
        return rc, {"changed": set(), "added_or_mod": set(), "deleted": set()}, stderr or out, False
    diff = _parse_name_status(out)
    if working:
        u_rc, u_out, u_err = run_git(root, ["ls-files", "--others", "--exclude-standard"])
        if u_rc != 0:
            return u_rc, diff, u_err or u_out, False
        for line in u_out.splitlines():
            path = line.strip().replace("\\", "/")
            if path:
                diff["changed"].add(path)
                diff["added_or_mod"].add(path)
        return 0, diff, "", False
    _src, status_out, _serr = run_git(root, ["status", "--porcelain"])
    return 0, diff, "", bool(status_out.strip())


def _print_report(
    baseline: str, diff: dict[str, set[str]], dirty: bool, working: bool,
    mod_hits: list[tuple[dict, list[str], list[str]]],
    page_hits: list[tuple[dict, list[str], list[str]]],
    uncovered: list[str],
) -> None:
    target_ref = "WORKING" if working else "HEAD"
    print(f"# Diff stale: {baseline}..{target_ref} ({len(diff['changed'])} file đổi)")
    if dirty:
        print("LƯU Ý: working tree còn thay đổi chưa commit — truyền --working để quét cả phần này.")
    _print_section("Modules bị ảnh hưởng", mod_hits)
    _print_section("Pages bị ảnh hưởng", page_hits)
    print(f"\n## File mới/sửa chưa node nào phủ ({len(uncovered)})")
    if not uncovered:
        print("(không có)")
        return
    for path in uncovered:
        print(f"- {path}")


def _set_baseline(root: Path, manifest_path: Path, manifest: dict) -> int:
    rc, out, stderr = run_git(root, ["rev-parse", "HEAD"])
    if rc != 0 or not out.strip():
        print(f"LỖI lấy HEAD: {stderr.strip() or out.strip() or 'không phải repo git'}", file=sys.stderr)
        return 2
    head = out.strip()
    manifest["baseline_commit"] = head
    save_json(manifest_path, manifest)
    print(f"ĐÃ GHI: baseline_commit = {head[:12]} ({manifest_path.relative_to(root).as_posix()})")
    return 0


def main(argv: list[str] | None = None) -> int:
    force_utf8()
    parser = argparse.ArgumentParser(description="Tìm modules/pages cần cập nhật từ git diff.")
    parser.add_argument("repo_root", nargs="?", default=".")
    parser.add_argument("--wiki-dir", default="docs/wiki")
    parser.add_argument("--since", default="", help="So sánh từ commit này thay cho baseline_commit")
    parser.add_argument("--working", action="store_true", help="Quét cả thay đổi chưa commit và file untracked")
    parser.add_argument("--apply", action="store_true", help="Chuyển status='done' -> 'stale' trong manifest.json")
    parser.add_argument("--set-baseline", action="store_true", help="Ghi git HEAD hiện tại vào baseline_commit")
    ns = parser.parse_args(argv)

    root = Path(ns.repo_root).expanduser().resolve()
    manifest_path = root / ns.wiki_dir / "_meta" / "manifest.json"
    manifest, err = load_json(manifest_path)
    if err or manifest is None:
        print(f"LỖI: {err}", file=sys.stderr)
        return 2
    if ns.set_baseline:
        return _set_baseline(root, manifest_path, manifest)

    baseline = (ns.since or str(manifest.get("baseline_commit") or "")).strip()
    if not baseline:
        print("LỖI: thiếu baseline_commit trong manifest.json — truyền --since <commit>.", file=sys.stderr)
        return 2

    rc, diff, err_msg, dirty = _collect_diff(root, baseline, ns.working)
    if rc != 0:
        print(f"LỖI git diff ({baseline}): {err_msg.strip()}", file=sys.stderr)
        return 2

    mod_hits, mod_covered = _match_items(manifest.get("modules") or [], diff)
    page_hits, page_covered = _match_items(manifest.get("pages") or [], diff)
    covered = mod_covered | page_covered
    wiki_rel = Path(ns.wiki_dir).as_posix().strip("/")
    uncovered = sorted(p for p in diff["added_or_mod"] if p not in covered and not _is_ignored(p, wiki_rel))

    _print_report(baseline, diff, dirty, ns.working, mod_hits, page_hits, uncovered)

    if ns.apply:
        updated = 0
        for item, _matched, _gone in (*mod_hits, *page_hits):
            if item.get("status", "done") == "done":
                item["status"] = "stale"
                updated += 1
        if updated:
            save_json(manifest_path, manifest)
        print(f"\nĐÃ GHI: chuyển {updated} mục từ 'done' -> 'stale' (giữ nguyên baseline_commit).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
