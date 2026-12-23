# Repo Wiki Builder — hợp đồng văn bản

Hai file chữ định nghĩa toàn bộ hành vi của skill: [`SKILL.md`](../../../repo-wiki-builder/SKILL.md) (128 dòng) là luật, [`formats.md`](../../../repo-wiki-builder/references/formats.md) (132 dòng) là schema. Script chỉ thực thi những gì hai file này nói.

## Ba chế độ trên cùng một metadata

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L19-L25) tách ba chế độ: `lite` (mặc định) = `ARCHITECTURE.md` + mỗi module một trang 40–120 dòng + `SUMMARY.md`; `full` thêm cây `pages/` khi người dùng duyệt cây đó trước; `incremental` chỉ chạy `diff_stale.py --apply` và sửa đúng mục bị đánh `stale` ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L25)). [`formats.md`](../../../repo-wiki-builder/references/formats.md#L60) chốt rằng `lite` phải có `pages: []`. Vì cả ba chế độ đọc chung [`manifest.json`](../_meta/manifest.json), nâng cấp không phải viết lại — chỉ thêm trang.

## Bất biến

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L27-L34) đặt sáu ràng buộc mà validator dò được:

- Không mô tả code chưa đọc; mọi khẳng định có link tương đối + `#Lx-Ly` thật.
- Cấm `file://` và đường dẫn tuyệt đối — [`validate_wiki.py`](../../../repo-wiki-builder/scripts/validate_wiki.py#L235-L250) báo `FILE_SCHEME`, `ABS_LINK` và `OUTSIDE_REPO`, còn `ABS_REPO_ROOT` phạt metadata ([:121-L122](../../../repo-wiki-builder/scripts/validate_wiki.py#L121-L122)), `ABS_SOURCE`/`BAD_SOURCE`/`OUTSIDE_REPO` phạt `sources` ([:82-L107](../../../repo-wiki-builder/scripts/validate_wiki.py#L82-L107)) và `OUTSIDE_WIKI` chặn `slug`/`parent` thoát khỏi thư mục wiki ([:411-L413](../../../repo-wiki-builder/scripts/validate_wiki.py#L411-L413)).
- Chỉ ghi trong `docs/wiki/`, không đụng mã nguồn.
- Không tự commit/push.
- Báo cáo chỉ được nói "đã kiểm chứng" khi `validate_wiki.py` chạy thật và exit 0 ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L34)).

## Layout và độ sâu link

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L36-L49) quy định cây `docs/wiki/`. Điểm dễ sai nhất là số `../` phụ thuộc vị trí file: [`formats.md`](../../../repo-wiki-builder/references/formats.md#L62-L91) dùng `../../` cho `ARCHITECTURE.md`, còn [`formats.md`](../../../repo-wiki-builder/references/formats.md#L93-L119) dùng `../../../` cho `modules/<slug>.md`. Trang lồng trong `pages/<cha>/` phải tăng thêm một bậc ([`formats.md`](../../../repo-wiki-builder/references/formats.md#L121-L132)).

## Quy trình 4 bước

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L51-L91): quét → khai báo module → viết trang → kiểm chứng và ghi baseline. Bước 2 có các ràng buộc: chọn `locale` theo ngôn ngữ người dùng/README ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L67)), repo lớn gom ~8–15 module chính ([:68](../../../repo-wiki-builder/SKILL.md#L68)), cấm sao chép một-một cấu trúc thư mục thành module ([:69](../../../repo-wiki-builder/SKILL.md#L69)), và bắt xin duyệt cây trang trước khi viết tầng `full` ([:70](../../../repo-wiki-builder/SKILL.md#L70)). Ở bước 4, module còn `planned` biến link tới nó thành cảnh báo `PENDING_PAGE` thay vì lỗi ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L71), [`validate_wiki.py`](../../../repo-wiki-builder/scripts/validate_wiki.py#L210-L218)).

## Schema manifest.json

[`formats.md`](../../../repo-wiki-builder/references/formats.md#L7-L45) cho một bản mẫu đầy đủ, [`formats.md`](../../../repo-wiki-builder/references/formats.md#L47-L59) ấn định ràng buộc từng trường. Ba trường hay sai nhất khi viết tay:

| Trường | Ràng buộc | Nguồn |
|---|---|---|
| `repo_root` | phải tương đối, tuyệt đối bị `ABS_REPO_ROOT` | [`formats.md`](../../../repo-wiki-builder/references/formats.md#L49) |
| `sources` | file/thư mục/glob **thật** trong repo, dùng `/` | [`formats.md`](../../../repo-wiki-builder/references/formats.md#L54) |
| `pages[].parent` | slug trang cha; vị trí file suy ra tự động | [`formats.md`](../../../repo-wiki-builder/references/formats.md#L56) |

`ordinal` chỉ có ý nghĩa ở tầng `full`: nó sắp thứ tự trang anh em trong [`SUMMARY.md`](../SUMMARY.md) ([`formats.md`](../../../repo-wiki-builder/references/formats.md#L58)).

## Bước 4 trong thực tế

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L84-L87) cho hai lệnh nối tiếp — sinh index rồi kiểm chứng — và [SUMMARY.md](../SUMMARY.md) của repo này là output của lệnh đầu. [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L89-L90) chốt bước đóng gói: lặp sửa tới khi 0 lỗi, rồi ghi `baseline_commit` bằng `diff_stale.py . --set-baseline` (kèm nhắc chạy lại sau commit nếu working tree đang dirty). [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L93-L102) mở đường tăng cường: hai biến thể lệnh ở [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L98-L99) — `--apply` so các commit đã chốt, `--working --apply` quét thêm file chưa commit và untracked — và [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L102) cập nhật bằng `--set-baseline` (nếu cập nhật trước khi commit thì giữ `baseline_commit` ở HEAD cũ). [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L121) ghi rõ validator bỏ qua link nằm trong code fence/inline code nhưng vẫn kiểm link có nhãn bọc backtick; chi tiết cơ chế nằm ở [rwb-scripts](rwb-scripts.md).

## Anti-pattern đáng nhớ

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L104-L113) liệt kê tám anti-pattern. Bốn cái quyết định chất lượng trang: khẳng định cơ chế chỉ theo comment mà không grep điểm gọi ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L106)), nói "không chỗ nào gọi X" mà chưa grep ([:107](../../../repo-wiki-builder/SKILL.md#L107)), tách mỗi file < ~60 dòng thành trang riêng ([:108](../../../repo-wiki-builder/SKILL.md#L108)) — lý do module Use gộp 15 lá vào một trang — và dán khoảng dòng quá rộng như `#L1-L200` cho luận điểm vài dòng ([:109](../../../repo-wiki-builder/SKILL.md#L109)). Bốn cái còn lại có hậu quả dây chuyền: `replace("../", "../../")` hàng loạt phá link đã đúng và [`--fix`](../../../repo-wiki-builder/scripts/validate_wiki.py#L278-L312) không cứu nổi ([:110](../../../repo-wiki-builder/SKILL.md#L110)); viết tay `SUMMARY.md` thì lần chạy [`sync_index.py`](../../../repo-wiki-builder/scripts/sync_index.py#L147) kế tiếp đè lên ([:111](../../../repo-wiki-builder/SKILL.md#L111)); chép `git status` nhất thời hoặc đưa file nén vào `sources` khiến [`diff_stale.py --working`](../../../repo-wiki-builder/scripts/diff_stale.py#L87-L96) báo nhiễu ([:112](../../../repo-wiki-builder/SKILL.md#L112)); giữ heading rỗng kiểu "Không áp dụng" làm trang đọc như bị cắt ([:113](../../../repo-wiki-builder/SKILL.md#L113)).

## Xem thêm

- [`manifest.json`](../_meta/manifest.json) — bản khai đang áp dụng cho repo này
- [Repo Wiki Builder — 5 script stdlib](rwb-scripts.md) — phần thực thi
