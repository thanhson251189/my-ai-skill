# Đóng gói và phân phối

Module này là lớp "repo này cài và dùng bằng cách nào": [`README.md`](../../../README.md) (93 dòng), [`.gitignore`](../../../.gitignore) (6 dòng) và ba bản [`LICENSE`](../../../LICENSE).

## Một repo, hai skill

[`README.md`](../../../README.md#L3-L10) khai hai skill ngay đầu, kèm giấy phép MIT và yêu cầu mỗi bản cài mang file trong thư mục skill. [`README.md`](../../../README.md#L8) chốt một quy tắc cấu trúc: **không đặt `SKILL.md` ở gốc repo**, vì CLI quản lý skill sẽ ngừng tìm thư mục con trừ khi có `--full-depth`. Đây là lý do repo trông "thiếu file" so với chuẩn skill một-skills-một-repo.

## Cài đặt

Cần Node.js ([`README.md`](../../../README.md#L32)), và lệnh mẫu liệt kê rõ từng agent thay vì dùng `--all` ([`README.md`](../../../README.md#L35)). [`README.md`](../../../README.md#L38) giải thích hai chi tiết dễ nhầm trên Windows: không cần `--copy` vì CLI tự dùng junction, còn `--copy` tạo bản độc lập **không tự đồng bộ**. [`README.md`](../../../README.md#L48) nêu giới hạn của `update`: bản cài từ đường dẫn nội bộ bị bỏ qua với thông báo `Local path`. [`README.md`](../../../README.md#L52) là chỗ duy nhất nói rõ bản thật nằm ở `~/.agents/skills/`, agent nào nhận liên kết, agent nào nhận bản chép, và khi nào phải chép tay nguyên thư mục skill.

## Mẫu cấu hình nối skill vào dự án

README dành hai khối cho việc này, và chúng là cách skill "tự chạy" mà không cần người dùng nhắc:

- [`README.md`](../../../README.md#L58-L67) — khối `## Quy chuẩn code` dán vào `AGENTS.md`/`CLAUDE.md`, bắt agent nạp Use và cấm bỏ bước kiểm tra.
- [`README.md`](../../../README.md#L77-L88) — khối `## Bản đồ mã nguồn`: repo chưa có `docs/wiki/` thì hỏi xác nhận một câu trước khi chạy `lite` lần đầu ([:83](../../../README.md#L83), ghi chú ở [:88](../../../README.md#L88) cho đổi sang "tự chạy" nếu muốn); đã có thì đọc `ARCHITECTURE.md` + `SUMMARY.md` trước khi grep ([:84](../../../README.md#L84)); trước commit thay đổi đáng kể thì tự chạy `incremental` với `diff_stale.py --working --apply` ([:85](../../../README.md#L85)). [`README.md`](../../../README.md#L67) nhắc gộp hai khối nếu dùng cả hai skill.

## Ba chế độ gọi skill

[`README.md`](../../../README.md#L73-L75) đưa nguyên văn câu gọi cho từng chế độ — `lite` mặc định, `full` phải duyệt cây trang trước, `incremental` dựa trên `git diff`. [`README.md`](../../../README.md#L71) nói thêm agent hỗ trợ gọi tay có thể mở đầu bằng `/skill:repo-wiki-builder`.

## Wiki nằm ở đâu trong git

[`README.md`](../../../README.md#L90-L93) đưa hai lựa chọn: commit `docs/wiki/` để nhiều máy dùng chung, hoặc ghi `docs/wiki/` vào `.git/info/exclude` nếu không muốn thêm thư mục lạ vào repo chung — cách sau chỉ ảnh hưởng máy cục bộ. [`README.md`](../../../README.md#L56) cho thấy Use thì không cần cấu hình gì thêm.

## Giấy phép và file bị loại

Ba bản `LICENSE` giống nhau (gốc, `universal-software-engineering/`, `repo-wiki-builder/`) vì [`README.md`](../../../README.md#L10) buộc mỗi bản cài mang giấy phép riêng. [`.gitignore`](../../../.gitignore#L1-L6) loại `.qoder/`, `__pycache__/` và `*.pyc`; [`SKIP_DIRS`](../../../repo-wiki-builder/scripts/common.py#L20-L26) lặp lại danh sách đó trong script để scanner không mô tả file do IDE sinh.

## Điểm dễ vấp khi cài

- [`README.md`](../../../README.md#L32) phản đối `--all`: nó cài vào mọi agent CLI hỗ trợ, tức hàng chục thư mục thừa. [`README.md`](../../../README.md#L38) nói cách ngược lại — giữ lại mỗi `-a` của agent bạn thực dùng.
- [`README.md`](../../../README.md#L46) nhắc tên trong `skills update` phải là tên skill: bản này là `repo-wiki-builder`, không phải tên repo.
- [`README.md`](../../../README.md#L50) mô tả vòng lặp xác nhận: `list -g` → mở lại agent hoặc `/reload`, và bản copy tay có thể **che** bản CLI nên phải xoá trước.
- [`README.md`](../../../README.md#L52) ấn định cách sửa tay khi agent không thấy skill: chép **nguyên thư mục** gồm `references/`, `LICENSE` và `scripts/` nếu có — thiếu `references/` thì bảng route ngôn ngữ chết vì agent không tìm được lá.
- [`README.md`](../../../README.md#L54-L56) cho biết Use không cần runtime hay cấu hình gì thêm; agent hỗ trợ có thể gọi thẳng `/skill:universal-software-engineering`.

## Việc còn dở

[`README.md`](../../../README.md#L54-L56) mô tả cách dùng nhưng repo chưa có script đóng gói hay release nào: mọi thao tác cài đặt vẫn là lệnh `npx skills` chạy tay, và chưa có chỗ nào kiểm tra hộ bản cài đã khớp repo hay chưa.
