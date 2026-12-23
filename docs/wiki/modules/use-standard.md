# Use — lớp quy tắc chung

Module gồm ba file chữ, không có code: [`SKILL.md`](../../../universal-software-engineering/SKILL.md) (105 dòng) là entry point agent nạp khi nhận việc code, hai file trong [`references/`](../../../universal-software-engineering/references/workflow.md) bổ sung quy trình làm việc và cách tách file.

## SKILL.md — cái gì được nạp trước

Frontmatter [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L1-L6) khai phạm vi kích hoạt — cả trường hợp người dùng không nhắc "best practice" — và loại trừ hỏi khái niệm thuần tuý, tức skill không nạp khi không có file nào sắp bị sửa.

Mặt trận mở đầu là mặt trận chi phí token: phần đầu [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L8-L19) đặt mười nguyên tắc không phụ thuộc ngôn ngữ, nổi bật là "theo dự án trước" ([:10](../../../universal-software-engineering/SKILL.md#L10)) và cấm tự `commit`/`push` ([:18](../../../universal-software-engineering/SKILL.md#L18)). Mục quy trình làm việc nằm ở [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L38-L40), cách suy ra lệnh kiểm tra ở [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L42-L54), và định nghĩa "Hoàn thành" gồm bốn quy tắc ở [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L56-L74).

Điều đáng chú ý về mặt thiết kế: file **không pin phiên bản thư viện**. [`README.md`](../../../README.md#L16-L18) giải thích lý do — mọi lệnh lint/test phải suy ra từ chính repo (`pyproject.toml`, `package.json`, `Makefile`) thay vì hardcode `ruff==0.x`. [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L42-L54) hiện thực hoá điều này bằng bốn bước ưu tiên: nhìn repo trước (lệnh đã khai báo → toolchain sẵn có → dự án mới tạo → dừng và báo nếu không chạy được), rồi mới đọc file tham chiếu ngôn ngữ.

## workflow.md — quy trình 5 bước

[`workflow.md`](../../../universal-software-engineering/references/workflow.md#L5-L24) quy trình hoá thành: hiểu phạm vi → đọc code thật → lập kế hoạch → sửa nhỏ → kiểm chứng. Hai phần cứng nhất nằm ở cuối:

- [`workflow.md`](../../../universal-software-engineering/references/workflow.md#L32-L40) liệt kê nhóm thao tác phải hỏi trước (xoá hàng loạt, `git reset --hard`, `git push --force`, `git stash`/`restore` khi dirty, `DROP TABLE`, ghi đè dữ liệu production).
- [`workflow.md`](../../../universal-software-engineering/references/workflow.md#L46) yêu cầu thu hồi/đổi secret ngay khi lỡ commit, vì xoá khỏi commit mới không xoá được lịch sử git.

Định nghĩa "hoàn thành" nằm ở [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L56-L74) (chỉ xong khi đã chạy thật lệnh kiểm tra và báo kết quả rõ ràng). Phần cuối [`workflow.md`](../../../universal-software-engineering/references/workflow.md#L70-L78) là mục bàn giao nhiều phiên (`GOAL.md`, `HANDOFF.md`, `lessons.md`) — chỉ dùng khi repo đã có sẵn hoặc người dùng yêu cầu.

## project-structure.md — khi nào tách file

Đây là file trả lời câu hỏi "code mới để đâu". [`project-structure.md`](../../../universal-software-engineering/references/project-structure.md#L19-L24) đưa ngưỡng cảnh báo/đề xuất tách kèm cách đếm dòng (chỉ đếm dòng code, bỏ dòng trống và comment). [`project-structure.md`](../../../universal-software-engineering/references/project-structure.md#L34) nêu ngoại lệ không áp ngưỡng (file test, code sinh tự động, cấu hình/dữ liệu tĩnh, entry point và component UI). [`project-structure.md`](../../../universal-software-engineering/references/project-structure.md#L38-L41) đặt quy tắc giữa các tính năng: không import chéo ruột và chỉ đưa vào `shared/` khi có từ 3 chỗ dùng thực tế.

## Bảng route 17 dòng

[`SKILL.md`](../../../universal-software-engineering/SKILL.md#L82-L100) là cầu nối duy nhất giữa entry point và 15 lá: mỗi dòng ánh một ngôn ngữ sang `references/<lá>.md`. Hai dòng đầu của bảng không phải ngôn ngữ — cấu trúc thư mục và quy trình git — nên [`workflow.md`](../../../universal-software-engineering/references/workflow.md) và [`project-structure.md`](../../../universal-software-engineering/references/project-structure.md) được xếp chung module này thay vì sang [Use — 15 file tham chiếu ngôn ngữ](use-langs.md).

Ba tình huống bảng xử lý riêng: [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L91) chuyển `.ps1` sang lá PowerShell dù người dùng gọi "Shell"; [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L100) nói rõ lá office **không** kèm lá TypeScript; [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L102-L104) ấn định file config/CI không đọc lá nào, và dự án đa ngôn ngữ thì đọc nhiều lá.

## Bẫy khi dùng

| Bẫy | Hệ quả | Chỗ chặn |
|---|---|---|
| Agent đọc hết `references/` | tốn hàng nghìn dòng cho một việc nhỏ | [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L76-L79) |
| Agent tự bịa lệnh test | báo "đã kiểm" trên lệnh chưa từng chạy | [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L52-L58) |
| Agent coi lỗi môi trường là lỗi code hoặc báo đã kiểm | che mất nguyên nhân thật (thiếu công cụ/quyền/mạng) | [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L61) |

## Liên kết

- 15 file lá mà module này route tới: [Use — 15 file tham chiếu ngôn ngữ](use-langs.md)
- Cách repo cài hai skill vào agent: [Đóng gói và phân phối](packaging.md)
