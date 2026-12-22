# Use — lớp quy tắc chung

Module gồm ba file chữ, không có code: [`SKILL.md`](../../../universal-software-engineering/SKILL.md) (105 dòng) là entry point agent nạp khi nhận việc code, hai file trong [`references/`](../../../universal-software-engineering/references/workflow.md) bổ sung quy trình làm việc và cách tách file.

## SKILL.md — cái gì được nạp trước

Frontmatter [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L1-L6) khai phạm vi kích hoạt — cả trường hợp người dùng không nhắc "best practice" — và loại trừ hỏi khái niệm thuần tuý, tức skill không nạp khi không có file nào sắp bị sửa.

Mặt trận mở đầu là mặt trận chi phí token: phần đầu [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L8-L20) đặt mười nguyên tắc không phụ thuộc ngôn ngữ, nổi bật là "theo dự án trước" ([:10](../../../universal-software-engineering/SKILL.md#L10)) và cấm tự `commit`/`push` ([:18](../../../universal-software-engineering/SKILL.md#L18)). Bốn quy tắc cốt lõi nằm ở [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L42-L74), trong đó quy tắc "đọc trước khi sửa" đặt điều kiện để không mô tả code chưa đọc.

Điều đáng chú ý về mặt thiết kế: file **không pin phiên bản thư viện**. [`README.md`](../../../README.md#L16-L18) giải thích lý do — mọi lệnh lint/test phải suy ra từ chính repo (`pyproject.toml`, `package.json`, `Makefile`) thay vì hardcode `ruff==0.x`. [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L61-L66) hiện thực hoá điều này bằng cách bắt agent nêu lệnh nó định chạy và nguồn gốc của lệnh đó.

## workflow.md — quy trình 5 bước

[`workflow.md`](../../../universal-software-engineering/references/workflow.md#L5-L24) quy trình hoá thành: hiểu phạm vi → đọc code thật → lập kế hoạch → sửa nhỏ → kiểm chứng. Hai phần cứng nhất nằm ở cuối:

- [`workflow.md`](../../../universal-software-engineering/references/workflow.md#L32-L39) liệt kê nhóm thao tác phải hỏi trước (xoá hàng loạt, `git reset --hard`, push force, đổi CI, ghi đè file chưa commit).
- [`workflow.md`](../../../universal-software-engineering/references/workflow.md#L44-L46) yêu cầu thu hồi secret ngay khi thấy nó lọt vào commit, thay vì chỉ xoá khỏi log.

[`workflow.md`](../../../universal-software-engineering/references/workflow.md#L70-L78) chốt định nghĩa "hoàn thành": lệnh kiểm chứng đã chạy thật và nói rõ điều gì *chưa* được kiểm.

## project-structure.md — khi nào tách file

Đây là file trả lời câu hỏi "code mới để đâu". [`project-structure.md`](../../../universal-software-engineering/references/project-structure.md#L19-L24) đưa ngưỡng định lượng kèm cách đếm dòng (đếm file, không đếm cả thư mục). [`project-structure.md`](../../../universal-software-engineering/references/project-structure.md#L34) nêu ngoại lệ — script ngắn không bị buộc tách. [`project-structure.md`](../../../universal-software-engineering/references/project-structure.md#L38-L41) đặt luật cho code chạm nhiều tính năng: tách theo tính năng, không theo loại file.

## Bảng route 17 dòng

[`SKILL.md`](../../../universal-software-engineering/SKILL.md#L82-L100) là cầu nối duy nhất giữa entry point và 15 lá: mỗi dòng ánh một ngôn ngữ sang `references/<lá>.md`. Hai dòng đầu của bảng không phải ngôn ngữ — cấu trúc thư mục và quy trình git — nên [`workflow.md`](../../../universal-software-engineering/references/workflow.md) và [`project-structure.md`](../../../universal-software-engineering/references/project-structure.md) được xếp chung module này thay vì sang [Use — 15 file tham chiếu ngôn ngữ](use-langs.md).

Ba tình huống bảng xử lý riêng: [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L91) chuyển `.ps1` sang lá PowerShell dù người dùng gọi "Shell"; [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L100) nói rõ lá office **không** kèm lá TypeScript; [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L102-L104) ấn định file config/CI không đọc lá nào, và dự án đa ngôn ngữ thì đọc nhiều lá.

## Bẫy khi dùng

| Bẫy | Hệ quả | Chỗ chặn |
|---|---|---|
| Agent đọc hết `references/` | tốn hàng nghìn dòng cho một việc nhỏ | [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L76-L79) |
| Agent tự bịa lệnh test | báo "đã kiểm" trên lệnh chưa từng chạy | [`workflow.md`](../../../universal-software-engineering/references/workflow.md#L25-L31) |
| Agent coi cảnh báo dự kiến là lỗi | người dùng không phân biệt được gì nghiêm trọng | [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L55-L59) |

## Liên kết

- 15 file lá mà module này route tới: [Use — 15 file tham chiếu ngôn ngữ](use-langs.md)
- Cách repo cài hai skill vào agent: [Đóng gói và phân phối](packaging.md)
