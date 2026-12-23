"""Kiểm thử tự động thuần stdlib cho các script trong repo-wiki-builder."""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "repo-wiki-builder" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from common import matches_scope  # noqa: E402
from scan_repo import read_profile  # noqa: E402


def _remove_readonly(func: Any, path: str, _exc: Any) -> None:
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _run_script(script_name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script_name), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )


def _run_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
        timeout=30,
    )


class _TempRepoTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp_dir = tempfile.mkdtemp()
        self.base = Path(self._tmp_dir)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.addCleanup(self._cleanup)

    def _cleanup(self) -> None:
        shutil.rmtree(self._tmp_dir, onerror=_remove_readonly)

    def write_file(self, root: Path, rel: str, content: str) -> Path:
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def write_manifest(self, manifest: dict[str, Any]) -> Path:
        return self.write_file(
            self.repo,
            "docs/wiki/_meta/manifest.json",
            json.dumps(manifest, ensure_ascii=False, indent=2),
        )

    def write_minimal_wiki(self, manifest: dict[str, Any], arch_body: str | None = None) -> None:
        self.write_manifest(manifest)
        self.write_file(
            self.repo,
            "docs/wiki/ARCHITECTURE.md",
            arch_body if arch_body is not None else "# Repo\n\nMô tả ngắn.\n",
        )
        self.write_file(
            self.repo,
            "docs/wiki/SUMMARY.md",
            "# Repo — Repo Wiki\n\n- [Kiến trúc](ARCHITECTURE.md)\n",
        )

    def init_git_repo(self) -> str:
        _run_git(self.repo, "init")
        _run_git(self.repo, "config", "user.email", "test@example.com")
        _run_git(self.repo, "config", "user.name", "Test User")
        _run_git(self.repo, "add", ".")
        _run_git(self.repo, "commit", "-m", "initial")
        return _run_git(self.repo, "rev-parse", "HEAD").stdout.strip()


class MatchesScopeTests(unittest.TestCase):
    def test_root_and_empty_patterns(self) -> None:
        self.assertTrue(matches_scope("src/a.py", "."))
        self.assertTrue(matches_scope("a.py", "./"))
        self.assertTrue(matches_scope("src/sub/a.py", "././"))
        self.assertFalse(matches_scope("src/a.py", ""))
        self.assertFalse(matches_scope("src/a.py", "/"))
        self.assertFalse(matches_scope("", "."))

    def test_leading_dot_slash_and_dir_boundaries(self) -> None:
        self.assertTrue(matches_scope("src/a.py", "./src/a.py"))
        self.assertTrue(matches_scope("src/sub/a.py", "./src/"))
        self.assertFalse(matches_scope("src2/a.py", "src/"))
        self.assertFalse(matches_scope("src2/a.py", "src"))

    def test_single_star_does_not_cross_directory(self) -> None:
        self.assertTrue(matches_scope("src/a.py", "src/*.py"))
        self.assertFalse(matches_scope("src/sub/a.py", "src/*.py"))
        self.assertTrue(matches_scope("a.py", "*.py"))
        self.assertFalse(matches_scope("src/a.py", "*.py"))

    def test_double_star_and_wildcards(self) -> None:
        self.assertTrue(matches_scope("src/a.py", "src/**/*.py"))
        self.assertTrue(matches_scope("src/x/a.py", "src/**/*.py"))
        self.assertTrue(matches_scope("src/x/y/a.py", "src/**/*.py"))
        self.assertTrue(matches_scope("a.py", "**/*.py"))
        self.assertTrue(matches_scope("src/a.py", "**/*.py"))
        self.assertTrue(matches_scope("src/a.py", "src/**"))
        self.assertFalse(matches_scope("src2/a.py", "src/**"))
        self.assertTrue(matches_scope("src/a1.py", "src/a?.py"))
        self.assertFalse(matches_scope("src/a/b.py", "src/a?b.py"))
        self.assertTrue(matches_scope("src/a.py", "src/[ab].py"))
        self.assertFalse(matches_scope("src/c.py", "src/[ab].py"))
        self.assertTrue(matches_scope("src/b.py", "src/[!a].py"))
        self.assertFalse(matches_scope("src/a.py", "src/[!a].py"))
        self.assertFalse(matches_scope("src/a/b.py", "src/a[!x]b.py"))
        self.assertFalse(matches_scope("src/a.py", "src/[z-a].py"))


class ValidateWikiTests(_TempRepoTestCase):
    def test_valid_wiki_exits_zero(self) -> None:
        self.write_file(self.repo, "src/app.py", "line1\nline2\nline3\n")
        self.write_minimal_wiki(
            {
                "repo_root": ".",
                "mode": "lite",
                "modules": [
                    {
                        "slug": "core",
                        "title": "Core",
                        "sources": ["src/app.py"],
                        "depends_on": [],
                        "status": "done",
                    }
                ],
                "pages": [],
            },
            arch_body="# Repo\n\nXem [app.py:1-2](../../src/app.py#L1-L2).\n",
        )
        self.write_file(
            self.repo,
            "docs/wiki/modules/core.md",
            "# Core\n\nXem [app.py:1-2](../../../src/app.py#L1-L2).\n",
        )
        self.write_file(
            self.repo,
            "docs/wiki/SUMMARY.md",
            "# Repo\n\n- [Kiến trúc](ARCHITECTURE.md)\n- [Core](modules/core.md)\n",
        )
        proc = _run_script("validate_wiki.py", str(self.repo), "--strict")
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        self.assertIn("0 lỗi · 0 cảnh báo", proc.stdout)

    def test_blocks_outside_sources_and_links(self) -> None:
        secret = self.write_file(self.base, "outside.txt", "secret\nline2\n")
        self.write_file(self.repo, "src/ok.py", "ok\n")
        self.write_minimal_wiki(
            {
                "repo_root": ".",
                "mode": "lite",
                "modules": [
                    {
                        "slug": "core",
                        "title": "Core",
                        "sources": [
                            str(secret),
                            "../outside.txt",
                            "../*.txt",
                        ],
                        "depends_on": [],
                        "status": "done",
                    }
                ],
                "pages": [],
            },
            arch_body=(
                "# Repo\n\n"
                f"- [abs]({secret.as_posix()})\n"
                "- [esc](../../../outside.txt#L1-L2)\n"
                f"- [uri]({secret.as_uri()})\n"
            ),
        )
        self.write_file(
            self.repo,
            "docs/wiki/modules/core.md",
            "# Core\n\n[ok](../../../src/ok.py#L1-L1)\n",
        )
        self.write_file(
            self.repo,
            "docs/wiki/SUMMARY.md",
            "# Repo\n\n- [Kiến trúc](ARCHITECTURE.md)\n- [Core](modules/core.md)\n",
        )
        proc = _run_script("validate_wiki.py", str(self.repo))
        self.assertEqual(proc.returncode, 1, msg=proc.stdout + proc.stderr)
        self.assertIn("ABS_SOURCE", proc.stdout)
        self.assertIn("OUTSIDE_REPO", proc.stdout)
        self.assertIn("ABS_LINK", proc.stdout)
        self.assertIn("FILE_SCHEME", proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)

    def test_bad_manifest_types_report_structured_errors(self) -> None:
        self.write_minimal_wiki(
            {
                "repo_root": ".",
                "mode": "lite",
                "repo": "bad",
                "modules": {"x": {}},
                "pages": "bad",
            }
        )
        proc = _run_script("validate_wiki.py", str(self.repo))
        self.assertEqual(proc.returncode, 1, msg=proc.stdout + proc.stderr)
        self.assertIn("BAD_MANIFEST", proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)

    def test_bad_item_field_types_report_bad_manifest(self) -> None:
        self.write_file(self.repo, "src/a.py", "a\n")
        self.write_minimal_wiki(
            {
                "repo_root": ".",
                "mode": "full",
                "modules": [
                    {
                        "slug": "core",
                        "title": "Core",
                        "sources": "src/a.py",
                        "depends_on": "core",
                        "status": "planned",
                    }
                ],
                "pages": [
                    {
                        "slug": "overview",
                        "title": "Overview",
                        "sources": ["src/a.py"],
                        "ordinal": "x",
                        "status": "planned",
                    }
                ],
            }
        )
        proc = _run_script("validate_wiki.py", str(self.repo))
        self.assertEqual(proc.returncode, 1, msg=proc.stdout + proc.stderr)
        self.assertIn("BAD_MANIFEST", proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)

    def test_slug_traversal_never_reads_or_fixes_outside_wiki(self) -> None:
        self.write_file(self.repo, "src/app.py", "ok\n")
        outside_body = "# Victim\n\nBroken [app](app.py)\n"
        victim = self.write_file(self.base, "outside/victim.md", outside_body)
        self.write_minimal_wiki(
            {
                "repo_root": ".",
                "mode": "lite",
                "modules": [
                    {
                        "slug": "../../../../outside/victim",
                        "title": "Traversal",
                        "sources": ["src/app.py"],
                        "depends_on": [],
                        "status": "done",
                    }
                ],
                "pages": [],
            }
        )
        self.init_git_repo()
        for extra in ([], ["--only", "victim"]):
            proc = _run_script("validate_wiki.py", str(self.repo), "--fix", *extra)
            self.assertEqual(proc.returncode, 1, msg=proc.stdout + proc.stderr)
            self.assertIn("OUTSIDE_WIKI", proc.stdout)
            if not extra:
                self.assertIn("SLUG_FORMAT", proc.stdout)
            self.assertEqual(victim.read_text(encoding="utf-8"), outside_body)

    def test_falsy_invalid_types_and_bad_glob_source(self) -> None:
        self.write_file(self.repo, "src/a.py", "a\n")
        self.write_minimal_wiki(
            {
                "repo_root": [],
                "mode": [],
                "locale": [],
                "modules": [
                    {
                        "slug": "core",
                        "title": "Core",
                        "sources": ["src/[z-a].py"],
                        "depends_on": [],
                        "status": [],
                    },
                    {
                        "slug": "other",
                        "title": "Other",
                        "sources": ["src/a.py"],
                        "depends_on": [],
                        "status": "",
                    },
                ],
                "pages": [],
            }
        )
        proc = _run_script("validate_wiki.py", str(self.repo))
        self.assertEqual(proc.returncode, 1, msg=proc.stdout + proc.stderr)
        self.assertIn("BAD_MANIFEST", proc.stdout)
        self.assertIn("STATUS", proc.stdout)
        self.assertIn("BAD_SOURCE", proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)


class DiffStaleTests(_TempRepoTestCase):
    def test_root_dot_and_dot_slash_sources_match_changes(self) -> None:
        self.write_file(self.repo, "src/a.py", "v1\n")
        self.write_minimal_wiki(
            {
                "repo_root": ".",
                "mode": "lite",
                "baseline_commit": "",
                "modules": [
                    {"slug": "dot", "title": "Dot", "sources": ["."], "status": "done"},
                    {"slug": "slash", "title": "Slash", "sources": ["./"], "status": "done"},
                ],
                "pages": [],
            }
        )
        head = self.init_git_repo()
        self.write_file(self.repo, "src/a.py", "v2\n")
        proc = _run_script("diff_stale.py", str(self.repo), "--since", head, "--working")
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        self.assertIn("- dot (status=done): src/a.py", proc.stdout)
        self.assertIn("- slash (status=done): src/a.py", proc.stdout)
        self.assertIn("## File mới/sửa chưa node nào phủ (0)", proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)

    def test_single_star_glob_only_hits_direct_children(self) -> None:
        self.write_file(self.repo, "src/a.py", "v1\n")
        self.write_file(self.repo, "src/sub/b.py", "v1\n")
        self.write_minimal_wiki(
            {
                "repo_root": ".",
                "mode": "lite",
                "baseline_commit": "",
                "modules": [
                    {"slug": "top", "title": "Top", "sources": ["src/*.py"], "status": "done"},
                ],
                "pages": [],
            }
        )
        head = self.init_git_repo()
        self.write_file(self.repo, "src/a.py", "v2\n")
        self.write_file(self.repo, "src/sub/b.py", "v2\n")
        proc = _run_script("diff_stale.py", str(self.repo), "--since", head, "--working")
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        self.assertIn("- top (status=done): src/a.py", proc.stdout)
        self.assertNotIn("- top (status=done): src/a.py, src/sub/b.py", proc.stdout)
        self.assertIn("- src/sub/b.py", proc.stdout)

    def test_set_baseline_ignores_wiki_dir_but_warns_on_code_dirty(self) -> None:
        self.write_file(self.repo, "src/a.py", "v1\n")
        self.init_git_repo()
        self.write_minimal_wiki(
            {
                "repo_root": ".",
                "mode": "lite",
                "baseline_commit": "",
                "modules": [],
                "pages": [],
            }
        )
        clean_proc = _run_script("diff_stale.py", str(self.repo), "--set-baseline")
        self.assertEqual(clean_proc.returncode, 0, msg=clean_proc.stdout + clean_proc.stderr)
        self.assertIn("ĐÃ GHI: baseline_commit =", clean_proc.stdout)
        self.assertNotIn("CẢNH BÁO:", clean_proc.stdout)

        self.write_file(self.repo, "src/a.py", "v2\n")
        dirty_proc = _run_script("diff_stale.py", str(self.repo), "--set-baseline")
        self.assertEqual(dirty_proc.returncode, 0, msg=dirty_proc.stdout + dirty_proc.stderr)
        self.assertIn("ĐÃ GHI: baseline_commit =", dirty_proc.stdout)
        self.assertIn("CẢNH BÁO:", dirty_proc.stdout)
        self.assertIn("src/a.py", dirty_proc.stdout)

    def test_bad_manifest_exits_two_without_traceback(self) -> None:
        self.write_manifest({"repo_root": ".", "baseline_commit": "HEAD", "modules": {"x": {}}})
        proc = _run_script("diff_stale.py", str(self.repo))
        self.assertEqual(proc.returncode, 2, msg=proc.stdout + proc.stderr)
        self.assertIn("LỖI:", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_invalid_glob_source_exits_two_without_traceback(self) -> None:
        self.write_manifest(
            {
                "repo_root": ".",
                "baseline_commit": "HEAD",
                "modules": [
                    {"slug": "core", "title": "Core", "sources": ["src/[z-a].py"], "status": "done"}
                ],
                "pages": [],
            }
        )
        proc = _run_script("diff_stale.py", str(self.repo))
        self.assertEqual(proc.returncode, 2, msg=proc.stdout + proc.stderr)
        self.assertIn("LỖI:", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)


class ScanRepoTests(_TempRepoTestCase):
    def test_detects_nested_test_directories(self) -> None:
        self.write_file(self.repo, "tests/unit/test_x.py", "def test_ok():\n    assert True\n")
        self.write_file(self.repo, "packages/api/src/test/java/AppTest.java", "class AppTest {}\n")
        profile = read_profile(self.repo)
        self.assertEqual(profile["test_dirs"], ["packages/api/src/test", "tests"])


class SyncIndexTests(_TempRepoTestCase):
    def test_generates_summary_for_valid_manifest(self) -> None:
        self.write_manifest(
            {
                "repo_root": ".",
                "locale": "vi",
                "mode": "lite",
                "repo": {"name": "demo"},
                "modules": [
                    {
                        "slug": "core",
                        "title": "Core",
                        "summary": "Lõi xử lý.",
                        "sources": ["src/"],
                        "status": "done",
                    }
                ],
                "pages": [],
            }
        )
        proc = _run_script("sync_index.py", str(self.repo))
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        summary = (self.repo / "docs/wiki/SUMMARY.md").read_text(encoding="utf-8")
        self.assertIn("# demo — Repo Wiki", summary)
        self.assertIn("- [Core](modules/core.md) — Lõi xử lý.", summary)

    def test_bad_manifest_exits_two_without_traceback(self) -> None:
        self.write_manifest({"repo_root": ".", "repo": "x", "modules": {}})
        proc = _run_script("sync_index.py", str(self.repo))
        self.assertEqual(proc.returncode, 2, msg=proc.stdout + proc.stderr)
        self.assertIn("LỖI:", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)


if __name__ == "__main__":
    unittest.main()
