# my-ai-skill — Repo Wiki

_Chế độ: `lite` · Modules: 5/5._

- [Kiến trúc tổng quan](ARCHITECTURE.md)

## Modules

- [Use — lớp quy tắc chung](modules/use-standard.md) — SKILL.md của universal-software-engineering cùng hai file workflow và cấu trúc dự án: nguyên tắc mọi ngôn ngữ, cách suy ra lệnh lint/test từ repo, tiêu chuẩn 'hoàn thành'.
- [Use — 15 file tham chiếu ngôn ngữ](modules/use-langs.md) — Các lá trong references/: mỗi file theo ba mảng (repo tự khai báo ở đâu → bẫy phải biết → lỗi kinh điển), riêng office-automation.md theo khung khác.
- [Repo Wiki Builder — hợp đồng văn bản](modules/rwb-contract.md) — SKILL.md + references/formats.md: ba chế độ lite/full/incremental, sáu bất biến, layout docs/wiki/, quy trình 4 bước, schema manifest.json, tám anti-pattern.
- [Repo Wiki Builder — 5 script stdlib](modules/rwb-scripts.md) — 4 CLI + common.py, thuần stdlib, kèm bộ test unittest. scan_repo ưu tiên git ls-files (không chặn bin/), diff_stale có --working và --set-baseline; năm chỗ chạm đĩa.
- [Đóng gói và phân phối](modules/packaging.md) — README.md, .gitignore và ba bản LICENSE: luật không để SKILL.md ở gốc, lệnh cài qua npx skills, mẫu AGENTS.md/CLAUDE.md cho cả hai skill, cách gọi ba chế độ lite/full/incremental, docs/wiki/ commit hay exclude.

_Tự sinh bằng `scripts/sync_index.py` — không sửa tay._
