---
name: repo-wiki-builder
license: MIT
description: "Sinh bản đồ kiến trúc và wiki tinh gọn 2 tầng vào docs/wiki/: lite (mặc định, gọn cho AI) và full (mở rộng cho người đọc), kèm script kiểm chứng link/dòng nguồn và cập nhật tăng dần qua git diff. Dùng khi lập bản đồ repo, tạo/cập nhật repo wiki, tài liệu hoá kiến trúc mã nguồn. Trigger words — repo wiki, bản đồ repo, architecture doc, làm wiki, lập wiki, cập nhật wiki, docs/wiki, module map."
compatibility: "Cần Python 3.9+ (thuần stdlib). Không cần runtime hay MCP riêng."
---

# Repo Wiki Builder

Sinh tài liệu kiến trúc và wiki markdown trung lập trong `docs/wiki/` (hoặc `--wiki-dir`), chạy bằng Python 3.9+ thuần stdlib, không cần MCP hay database riêng.

Thiết kế theo 2 tầng dùng chung một lõi metadata (`_meta/manifest.json`) và bộ script kiểm chứng:

- **Tầng 1 — `lite` (mặc định):** dành cho AI Agent và dev tra nhanh. Một `ARCHITECTURE.md` + mỗi module đúng **1 file ngắn** (40–120 dòng) để đọc gọn trong 1 lượt.
- **Tầng 2 — `full`:** xây chồng lên tầng 1 khi người dùng cần tài liệu đọc sâu. Thêm `pages/` theo chủ đề; **không** ép sàn số từ, số sơ đồ Mermaid hay khung H2 cứng.

## Chế độ chạy

Nói rõ chế độ đang chạy trước khi bắt đầu (chưa hỏi thì mặc định `lite`):

| Chế độ | Làm gì | Khi nào dùng |
| --- | --- | --- |
| `lite` *(mặc định)* | `ARCHITECTURE.md` + `modules/<slug>.md` + `SUMMARY.md` | Cần AI hiểu repo nhanh, ít token, bảo trì rẻ. |
| `full` | Giữ nguyên tầng `lite` + thêm `pages/` cho người đọc (duyệt cây trước khi viết) | Repo lớn cần tài liệu kiến trúc/luồng/hướng dẫn đọc trên GitHub. |
| `incremental` | Chạy `diff_stale.py --apply`, chỉ sửa module/page bị đánh dấu `stale` | Đã có `docs/wiki/` với `baseline_commit` trong `manifest.json`. |

## Bất biến

- **Không mô tả code chưa đọc.** Không suy API, tham số, hành vi hay số dòng từ trí nhớ hoặc tên file.
- **Mọi khẳng định kỹ thuật có bằng chứng dòng thật:** dùng link tương đối kèm `#Lx-Ly` (ví dụ `[core.py:12-30](../../src/core.py#L12-L30)`). Cấm dùng `file://` hoặc đường dẫn tuyệt đối.
- **Không kéo dài gượng ép:** không viết mục rỗng, không chép nguyên văn README, không tách file nhỏ vụn chỉ để đủ số trang.
- **Chỉ ghi trong `docs/wiki/`** (hoặc `--wiki-dir`). Không đụng mã nguồn; chỉ thêm chỉ dẫn vào `AGENTS.md`/`CLAUDE.md` khi user đồng ý.
- **Không tự commit/push.**
- **Báo cáo trung thực:** chỉ nói "đã kiểm chứng" khi `validate_wiki.py` chạy thật và exit 0.

## Layout

```
docs/wiki/
├── ARCHITECTURE.md            # [lite + full] Bản đồ tổng quan repo
├── SUMMARY.md                 # [tự sinh] Mục lục do sync_index.py tạo, không sửa tay
├── _meta/
│   └── manifest.json          # Nguồn sự thật duy nhất: mode, baseline_commit, modules[], pages[]
├── modules/                   # [lite + full] 1 file/module (40–120 dòng)
│   └── <slug>.md
└── pages/                     # [chỉ khi full] Trang sâu cho người đọc
    ├── <slug>.md              # trang gốc hoặc trang cha
    └── <slug>/<child>.md      # trang con (suy từ parent)
```

## Quy trình 4 bước

Đặt `SKILL_DIR` = đường dẫn tuyệt đối tới thư mục chứa `SKILL.md` này; chạy từ gốc repo đích (`.`):

### 1. Khảo sát repo

```bash
python "$SKILL_DIR/scripts/scan_repo.py" .
```

Đọc tóm tắt output (ngôn ngữ, thư mục, manifest, điểm vào, test, CI, file lớn), rồi đọc thật `README*`, manifest chính, 1–3 file điểm vào và thư mục test để xác định: repo làm gì, ranh giới module thật ở đâu, ai gọi ai, lệnh build/test nằm ở đâu.

### 2. Chốt kế hoạch (`_meta/manifest.json`)

Đọc `references/formats.md` trước khi ghi file đầu tiên. Tạo `docs/wiki/_meta/manifest.json` (`repo_root` luôn là `"."`):

- **Chọn `locale`:** theo ngôn ngữ người dùng đang trao đổi (mặc định `vi` khi trao đổi tiếng Việt, hoặc theo ngôn ngữ `README` nếu chưa rõ).
- **Repo lớn (nhiều trăm file / monorepo):** gom ở mức package/subsystem chính (~8–15 module ở `lite`); nếu phạm vi quá rộng thì đề xuất thu hẹp để user duyệt thay vì đọc càn toàn cây.
- Liệt kê `modules[]` theo ranh giới code/import/build thật (không chép mù 1-1 từng thư mục con nhỏ).
- Nếu chạy **`full`**: thêm `pages[]` cho các chủ đề đáng đọc (kiến trúc tổng thể, luồng dữ liệu chính, quyết định thiết kế, hướng dẫn cài/test/sự cố). **Gom file nhỏ đồng dạng** (< ~60 dòng/file) thành 1 trang tổng hợp. In danh sách `pages[]` (title + goal + số nguồn) để **user duyệt trước khi viết**.
- Giữ mục chưa viết ở `status: "planned"` để link chéo chỉ báo cảnh báo `PENDING_PAGE`, không báo lỗi `BROKEN_LINK`.

### 3. Viết tài liệu

Theo mẫu trong `references/formats.md`:

- **`ARCHITECTURE.md`** (bắt buộc ở cả `lite` và `full`): repo làm gì, bảng module & chiều phụ thuộc, điểm vào, lệnh chạy/test, sơ đồ Mermaid ngắn nếu thật sự giúp hiểu nhanh.
- **`modules/<slug>.md`** (40–120 dòng/file): 1–2 câu tóm tắt, file chính kèm link `#Lx-Ly`, luồng/ranh giới & chỗ cấm gọi ngược, quy ước riêng, lệnh đặc thù (nếu có).
- **`pages/...`** (chỉ khi `full`): H1 khớp `title`, H2 tự do theo chủ đề. Dùng bảng khi liệt kê; chỉ vẽ Mermaid khi làm rõ luồng/kiến trúc (nhãn tiếng Việt có dấu bọc ngoặc kép `["..."]`).
- Gắn `status: "done"` trong `manifest.json` ngay sau khi viết xong mỗi file.

### 4. Đóng gói và kiểm chứng

```bash
python "$SKILL_DIR/scripts/sync_index.py" .
python "$SKILL_DIR/scripts/validate_wiki.py" .
```

- Lặp sửa → chạy lại `validate_wiki.py` tới khi **0 lỗi** (dùng `--fix` nếu chỉ sai prefix `../` khớp duy nhất 1 file; dùng `--strict` nếu muốn sạch cả cảnh báo).
- Ghi `baseline_commit` bằng `python "$SKILL_DIR/scripts/diff_stale.py" . --set-baseline` (repo chưa có git thì để `""` và nói rõ). Nếu working tree đang `dirty` (có file sửa/untracked chưa commit), nhắc user chạy lại `--set-baseline` sau khi commit để `diff_stale.py` không báo `stale` nhầm.
- Tuỳ chọn: hỏi user có muốn thêm 2–3 dòng vào `AGENTS.md`/`CLAUDE.md` trỏ tới `docs/wiki/ARCHITECTURE.md` và `docs/wiki/SUMMARY.md` trước khi grep toàn repo hay không.

## Cập nhật tăng dần (`incremental`)

Khi `_meta/manifest.json` đã có `baseline_commit`:

```bash
python "$SKILL_DIR/scripts/diff_stale.py" . --apply            # so các commit đã chốt (baseline..HEAD)
python "$SKILL_DIR/scripts/diff_stale.py" . --working --apply  # quét cả thay đổi chưa commit trước khi commit
```

Script liệt kê `modules`/`pages` có `sources` trúng diff, đánh dấu `status: "stale"` cho mục đang `done`, và báo file mới/sửa chưa node nào phủ. Chỉ viết lại mục `stale` (và thêm node nếu thật sự cần), sau đó chạy lại bước 4 và cập nhật `baseline_commit` bằng `diff_stale.py . --set-baseline` (nếu cập nhật trước khi commit thì giữ `baseline_commit` ở HEAD cũ cho tới khi commit xong).

## Anti-pattern cần tránh

- **Mô tả callback/cờ/cổng an toàn chỉ theo comment hoặc định nghĩa:** luôn `grep` điểm gọi thật trước khi khẳng định cơ chế.
- **Khẳng định phủ định ("không chỗ nào gọi X") mà chưa grep.**
- **Tách mỗi file nhỏ (< ~60 dòng) thành 1 trang/module riêng.**
- **Đoán số dòng hoặc dán khoảng quá rộng (`#L1-L200`) cho luận điểm vài dòng.**
- **Dùng `replace("../", "../../")` hàng loạt:** làm hỏng link đã đúng; sửa theo chiều sâu hoặc chạy `validate_wiki.py --fix`.
- **Viết `SUMMARY.md` bằng tay:** luôn sinh lại bằng `sync_index.py`.
- **Ghi trạng thái tạm thời hoặc lịch sử bản cũ đã xoá:** không chép `git status` nhất thời (file untracked/dirty), không kể lại bản cũ không còn trong repo, và không đưa file nhị phân/nén vào `sources`.
- **Giữ heading rỗng rồi ghi "Không có" / "Không áp dụng":** ví dụ `## Lệnh đặc thù` — không có nội dung thật thì bỏ hẳn mục đó.

## Scripts

| Lệnh | Tác dụng |
| --- | --- |
| `python "$SKILL_DIR/scripts/scan_repo.py" [ROOT] [--wiki-dir docs/wiki] [--out FILE]` | Tóm tắt repo (git, ngôn ngữ, thư mục, manifest, điểm vào, test, CI, file lớn). Chỉ ghi JSON khi có `--out`. |
| `python "$SKILL_DIR/scripts/sync_index.py" [ROOT] [--wiki-dir docs/wiki]` | Sinh lại `SUMMARY.md` từ `_meta/manifest.json` theo `locale` (`vi`/`en`). |
| `python "$SKILL_DIR/scripts/validate_wiki.py" [ROOT] [--wiki-dir docs/wiki] [--only SUBSTR] [--fix] [--strict]` | Kiểm chứng metadata, file tồn tại, đúng 1 H1, cấm `file://`, link tương đối và khoảng dòng `#Lx-Ly` thật. Bỏ qua link nằm trong code fence/inline code (vẫn kiểm link có nhãn bọc backtick). Exit 0 khi sạch. |
| `python "$SKILL_DIR/scripts/diff_stale.py" [ROOT] [--wiki-dir docs/wiki] [--since COMMIT] [--working] [--apply] [--set-baseline]` | Đối chiếu `git diff` với `sources` của `modules[]`/`pages[]`, báo file chưa phủ; `--working` quét cả thay đổi chưa commit/untracked; `--apply` chuyển `done` → `stale`; `--set-baseline` ghi `HEAD` hiện tại vào `baseline_commit`. |

Tất cả thuần stdlib, chạy được trên Windows (`python`) và POSIX (`python3`). Scripts tự ép UTF-8 khi in; nếu viết script tạm xử lý tiếng Việt trên Windows, đặt `PYTHONIOENCODING=utf-8` và ghi file thay vì nhét regex có backslash vào heredoc.

## References

- `references/formats.md` — schema `_meta/manifest.json` và mẫu gọn cho `ARCHITECTURE.md`, `modules/<slug>.md`, `pages/...`.
