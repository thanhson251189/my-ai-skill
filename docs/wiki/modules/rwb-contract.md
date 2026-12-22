# Repo Wiki Builder — hợp đồng văn bản

Hai file chữ định nghĩa toàn bộ hành vi của skill: [`SKILL.md`](../../../repo-wiki-builder/SKILL.md) (126 dòng) là luật, [`formats.md`](../../../repo-wiki-builder/references/formats.md) (132 dòng) là schema. Script chỉ thực thi những gì hai file này nói.

## Ba chế độ trên cùng một metadata

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L19-L25) tách ba chế độ: `lite` (mặc định) = `ARCHITECTURE.md` + mỗi module một trang 40–120 dòng + `SUMMARY.md`; `full` thêm cây `pages/` khi người dùng duyệt cây đó trước; `incremental` chỉ chạy `diff_stale.py --apply` và sửa đúng mục bị đánh `stale` ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L25)). [`formats.md`](../../../repo-wiki-builder/references/formats.md#L60) chốt rằng `lite` phải có `pages: []`. Vì cả ba chế độ đọc chung [`manifest.json`](../_meta/manifest.json), nâng cấp không phải viết lại — chỉ thêm trang.

## Bất biến

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L27-L34) đặt sáu ràng buộc mà validator dò được:

- Không mô tả code chưa đọc; mọi khẳng định có link tương đối + `#Lx-Ly` thật.
- Cấm `file://` và đường dẫn tuyệt đối — [`validate_wiki.py`](../../../repo-wiki-builder/scripts/validate_wiki.py#L149-L151) báo `FILE_SCHEME`, còn `ABS_REPO_ROOT` phạt metadata ([:68-L69](../../../repo-wiki-builder/scripts/validate_wiki.py#L68-L69)).
- Chỉ ghi trong `docs/wiki/`, không đụng mã nguồn.
- Không tự commit/push.
- Báo cáo chỉ được nói "đã kiểm chứng" khi `validate_wiki.py` chạy thật và exit 0 ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L34)).

## Layout và độ sâu link

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L36-L49) quy định cây `docs/wiki/`. Điểm dễ sai nhất là số `../` phụ thuộc vị trí file: [`formats.md`](../../../repo-wiki-builder/references/formats.md#L62-L91) dùng `../../` cho `ARCHITECTURE.md`, còn [`formats.md`](../../../repo-wiki-builder/references/formats.md#L93-L119) dùng `../../../` cho `modules/<slug>.md`. Trang lồng trong `pages/<cha>/` phải tăng thêm một bậc ([`formats.md`](../../../repo-wiki-builder/references/formats.md#L121-L132)).

## Quy trình 4 bước

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L51-L89): quét → khai báo module → viết trang → kiểm chứng và ghi baseline. Bước 2 có hai ràng buộc: [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L67) cấm sao chép một-một cấu trúc thư mục thành module, và [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L68) bắt xin duyệt cây trang trước khi viết tầng `full`. Ở bước 4, module còn `planned` biến link tới nó thành cảnh báo `PENDING_PAGE` thay vì lỗi ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L69), [`validate_wiki.py`](../../../repo-wiki-builder/scripts/validate_wiki.py#L124-L132)).

## Schema manifest.json

[`formats.md`](../../../repo-wiki-builder/references/formats.md#L7-L45) cho một bản mẫu đầy đủ, [`formats.md`](../../../repo-wiki-builder/references/formats.md#L47-L59) ấn định ràng buộc từng trường. Ba trường hay sai nhất khi viết tay:

| Trường | Ràng buộc | Nguồn |
|---|---|---|
| `repo_root` | phải tương đối, tuyệt đối bị `ABS_REPO_ROOT` | [`formats.md`](../../../repo-wiki-builder/references/formats.md#L49) |
| `sources` | file/thư mục/glob **thật** trong repo, dùng `/` | [`formats.md`](../../../repo-wiki-builder/references/formats.md#L54) |
| `pages[].parent` | slug trang cha; vị trí file suy ra tự động | [`formats.md`](../../../repo-wiki-builder/references/formats.md#L56) |

`ordinal` chỉ có ý nghĩa ở tầng `full`: nó sắp thứ tự trang anh em trong [`SUMMARY.md`](../SUMMARY.md) ([`formats.md`](../../../repo-wiki-builder/references/formats.md#L58)).

## Bước 4 trong thực tế

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L82-L85) cho hai lệnh nối tiếp — sinh index rồi kiểm chứng — và [SUMMARY.md](../SUMMARY.md) của repo này là output của lệnh đầu. [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L87-L88) chốt bước đóng gói: lặp sửa tới khi 0 lỗi, rồi ghi `baseline_commit` = HEAD bằng tay vào manifest, kèm nhắc re-baseline nếu working tree đang dirty. [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L91-L100) mở đường tăng cường: hai biến thể lệnh ở [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L95-L98) — `--apply` so các commit đã chốt, `--working --apply` quét thêm file chưa commit và untracked — và [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L100) buộc giữ `baseline_commit` ở HEAD cũ nếu cập nhật trước khi commit. [`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L119) chỉ tóm tắt validator bằng cụm "Bỏ qua code fence và inline code"; cơ chế thật dài hơn một bậc và có một hệ quả ngược, ghi ở [rwb-scripts](rwb-scripts.md).

## Anti-pattern đáng nhớ

[`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L102-L111) liệt kê tám anti-pattern. Bốn cái quyết định chất lượng trang: khẳng định cơ chế chỉ theo comment mà không grep điểm gọi ([`SKILL.md`](../../../repo-wiki-builder/SKILL.md#L104)), nói "không chỗ nào gọi X" mà chưa grep ([:105](../../../repo-wiki-builder/SKILL.md#L105)), tách mỗi file < ~60 dòng thành trang riêng ([:106](../../../repo-wiki-builder/SKILL.md#L106)) — lý do module Use gộp 15 lá vào một trang — và dán khoảng dòng quá rộng như `#L1-L200` cho luận điểm vài dòng ([:107](../../../repo-wiki-builder/SKILL.md#L107)). Bốn cái còn lại có hậu quả dây chuyền: `replace("../", "../../")` hàng loạt phá link đã đúng và [`--fix`](../../../repo-wiki-builder/scripts/validate_wiki.py#L180-L209) không cứu nổi ([:108](../../../repo-wiki-builder/SKILL.md#L108)); viết tay `SUMMARY.md` thì lần chạy [`sync_index.py`](../../../repo-wiki-builder/scripts/sync_index.py#L124) kế tiếp đè lên ([:109](../../../repo-wiki-builder/SKILL.md#L109)); chép `git status` nhất thời hoặc đưa file nén vào `sources` khiến [`diff_stale.py --working`](../../../repo-wiki-builder/scripts/diff_stale.py#L84-L92) báo nhiễu ([:110](../../../repo-wiki-builder/SKILL.md#L110)); giữ heading rỗng kiểu "Không áp dụng" làm trang đọc như bị cắt ([:111](../../../repo-wiki-builder/SKILL.md#L111)).

## Xem thêm

- [`manifest.json`](../_meta/manifest.json) — bản khai đang áp dụng cho repo này
- [Repo Wiki Builder — 5 script stdlib](rwb-scripts.md) — phần thực thi
