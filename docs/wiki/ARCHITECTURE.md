# my-ai-skill — Kiến trúc tổng quan

Repo này chứa **hai skill agent** đặt cạnh nhau trong một thư mục git, không có mã nguồn ứng dụng nào khác. Skill thứ nhất là bộ quy tắc viết code đa ngôn ngữ; skill thứ hai là công cụ sinh wiki cho repo. Repo không có file khai báo dependency ([`scan_repo.py`](../../repo-wiki-builder/scripts/scan_repo.py#L17-L22) không thấy manifest nào), vì script Python chỉ dùng stdlib.

## Hai skill

| Thư mục | Vai trò | Đầu vào chính |
|---|---|---|
| `universal-software-engineering/` | Quy tắc làm việc: đọc trước khi sửa, suy lệnh lint/test từ repo, 15 lá ngôn ngữ | [`SKILL.md`](../../universal-software-engineering/SKILL.md#L82-L100) |
| `repo-wiki-builder/` | Sinh + kiểm chứng `docs/wiki/` từ chính repo được mở | [`SKILL.md`](../../repo-wiki-builder/SKILL.md#L51-L91) |

Hai skill đọc nhau ở một điểm duy nhất: `repo-wiki-builder` ghi wiki vào `docs/wiki/` của repo đang mở, còn `universal-software-engineering` quyết định *cách* mô tả code (có bằng chứng, không bịa lệnh — [`SKILL.md`](../../universal-software-engineering/SKILL.md#L42-L53)). Ngoài ra chúng không chia sẻ file nào.

## Cách repo tổ chức tài liệu

```
my-ai-skill/
├─ universal-software-engineering/
│  ├─ SKILL.md              105 dòng — vào việc, 4 quy tắc, bảng route ngôn ngữ
│  └─ references/           15 file ngôn ngữ + workflow + project-structure
├─ repo-wiki-builder/
│  ├─ SKILL.md              128 dòng — hợp đồng ba chế độ lite/full/incremental
│  ├─ references/formats.md 132 dòng — schema manifest.json và layout
│  └─ scripts/              5 file Python stdlib (1358 dòng)
├─ tests/
│  └─ test_repo_wiki_builder.py  kiểm thử unittest thuần stdlib cho 5 script
└─ README.md                 93 dòng — cài đặt, mẫu AGENTS.md, cách gọi ba chế độ
```

`references/` của Use là **thư mục lá**: [`SKILL.md`](../../universal-software-engineering/SKILL.md#L76-L79) yêu cầu agent đọc đúng một file theo ngôn ngữ, không đọc cả cụm. Đây là lý do repo phình số file mà không phình số dòng agent phải nạp.

## Luồng dữ liệu của repo-wiki-builder

```mermaid
graph LR
  A[repo đang mở] --> B[scan_repo.py]
  B --> C[docs/wiki/_meta/manifest.json]
  C --> D[ARCHITECTURE + modules + pages]
  D --> E[validate_wiki.py]
  C --> F[sync_index.py]
  F --> G[SUMMARY.md]
  A --> H[diff_stale.py]
  H --> C
```

Metadata là điểm nối duy nhất: `sync_index.py`, `validate_wiki.py`, `diff_stale.py` cùng đọc `_meta/manifest.json`, còn `scan_repo.py` chỉ quét repo và trả profile ([`read_profile`](../../repo-wiki-builder/scripts/scan_repo.py#L149-L190)). Không script nào import script khác — mỗi file chỉ nạp helpers từ [`common.py`](../../repo-wiki-builder/scripts/common.py#L1-L18). Chi tiết từng script nằm ở [module `rwb-scripts`](modules/rwb-scripts.md).

## Trạng thái hiện tại

- Chế độ wiki: `lite` — 1 trang kiến trúc + 5 module, chưa có `pages/` (quy tắc chế độ: [`SKILL.md`](../../repo-wiki-builder/SKILL.md#L19-L25)).
- `SUMMARY.md` do [`sync_index.py`](../../repo-wiki-builder/scripts/sync_index.py#L90-L117) sinh, không sửa tay.
- Cập nhật tăng dần đi qua `diff_stale.py`; muốn quét cả thay đổi chưa commit thì thêm `--working` ([`SKILL.md`](../../repo-wiki-builder/SKILL.md#L98-L99)), chốt mốc commit bằng `--set-baseline` ([`SKILL.md`](../../repo-wiki-builder/SKILL.md#L90)).
- Repo có bộ kiểm thử tự động thuần stdlib tại [`test_repo_wiki_builder.py`](../../tests/test_repo_wiki_builder.py), chưa có CI workflow ([`scan_repo.py`](../../repo-wiki-builder/scripts/scan_repo.py#L27-L28)). Chạy `python -m unittest discover -s tests -v` sau khi sửa script; với wiki thì chạy [`validate_wiki.py`](../../repo-wiki-builder/scripts/validate_wiki.py#L377-L430).

## Đọc tiếp

- [Use — lớp quy tắc chung](modules/use-standard.md)
- [Use — 15 file tham chiếu ngôn ngữ](modules/use-langs.md)
- [Repo Wiki Builder — hợp đồng văn bản](modules/rwb-contract.md)
- [Repo Wiki Builder — 5 script stdlib](modules/rwb-scripts.md)
- [Đóng gói và phân phối](modules/packaging.md)
