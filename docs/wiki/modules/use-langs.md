# Use — 15 file tham chiếu ngôn ngữ

Thư mục [`references/`](../../../universal-software-engineering/references/python.md) chứa 15 lá, 347 dòng. Agent chỉ nạp lá tương ứng ngôn ngữ đang làm, theo bảng route trong [Use — lớp quy tắc chung](use-standard.md).

## Khuôn chung

14/15 file mở cùng một khung ba mảng: repo tự khai báo ở đâu → bẫy phải biết → lỗi kinh điển. [`python.md`](../../../universal-software-engineering/references/python.md#L3-L6) chỉ chỗ tra dependency và lệnh check; [`python.md`](../../../universal-software-engineering/references/python.md#L8-L13) gom bẫy. [`office-automation.md`](../../../universal-software-engineering/references/office-automation.md#L3-L15) là ngoại lệ: nó tổ chức theo đối tượng (Word/Excel/PPT/PDF) vì công cụ ở đây là MCP server chứ không phải toolchain.

## Bảng tra nhanh

| File | Dòng | Bẫy đặc trưng | Mốc |
|---|---|---|---|
| [`python.md`](../../../universal-software-engineering/references/python.md) | 21 | pytest thoát 5 khi chưa có test, hint không có checker | [`L8-L13`](../../../universal-software-engineering/references/python.md#L8-L13) |
| [`rust.md`](../../../universal-software-engineering/references/rust.md) | 22 | pin toolchain, cargo feature | [`L13-L18`](../../../universal-software-engineering/references/rust.md#L13-L18) |
| [`typescript.md`](../../../universal-software-engineering/references/typescript.md) | 22 | `tsconfig` khai khác chỗ chạy | [`L10-L17`](../../../universal-software-engineering/references/typescript.md#L10-L17) |
| [`go.md`](../../../universal-software-engineering/references/go.md) | 24 | `go.mod` ≠ phiên bản Go thực dùng | [`L9-L16`](../../../universal-software-engineering/references/go.md#L9-L16) |
| [`cpp.md`](../../../universal-software-engineering/references/cpp.md) | 20 | chuẩn C++ khai ở CMake, không ở file nguồn | [`L9-L18`](../../../universal-software-engineering/references/cpp.md#L9-L18) |
| [`bash.md`](../../../universal-software-engineering/references/bash.md) | 18 | `set -e` không đủ để fail sớm | [`L4-L15`](../../../universal-software-engineering/references/bash.md#L4-L15) |
| [`powershell.md`](../../../universal-software-engineering/references/powershell.md) | 27 | version 5.1 và 7 khác nhau chỗ escape | [`L16-L23`](../../../universal-software-engineering/references/powershell.md#L16-L23) |
| [`csharp.md`](../../../universal-software-engineering/references/csharp.md) | 19 | SDK trong `.csproj` quyết định cú pháp | [`L7-L14`](../../../universal-software-engineering/references/csharp.md#L7-L14) |
| [`java.md`](../../../universal-software-engineering/references/java.md) | 19 | release ≠ JDK cài trên máy | [`L7-L14`](../../../universal-software-engineering/references/java.md#L7-L14) |
| [`kotlin.md`](../../../universal-software-engineering/references/kotlin.md) | 22 | Gradle DSL và plugin repo | [`L12-L16`](../../../universal-software-engineering/references/kotlin.md#L12-L16) |
| [`dart.md`](../../../universal-software-engineering/references/dart.md) | 24 | `pubspec` vs Flutter SDK thật | [`L10-L19`](../../../universal-software-engineering/references/dart.md#L10-L19) |
| [`swift.md`](../../../universal-software-engineering/references/swift.md) | 24 | SwiftPM/Xcode/Pods ba đường khai khác nhau | [`L9-L17`](../../../universal-software-engineering/references/swift.md#L9-L17) |
| [`html-css.md`](../../../universal-software-engineering/references/html-css.md) | 18 | không có build = không có lint | [`L6-L13`](../../../universal-software-engineering/references/html-css.md#L6-L13) |
| [`sql.md`](../../../universal-software-engineering/references/sql.md) | 16 | dialect do server quyết, không do file | [`L7-L12`](../../../universal-software-engineering/references/sql.md#L7-L12) |
| [`office-automation.md`](../../../universal-software-engineering/references/office-automation.md) | 51 | mở file thật trước khi sửa | [`L8-L15`](../../../universal-software-engineering/references/office-automation.md#L8-L15) |

## Điểm chung hay lặp

8/15 file nhắc tới chuyện "thoát 0": một lệnh trả về 0 không chứng minh tính năng chạy đúng, và đây là chỗ [Use — lớp quy tắc chung](use-standard.md) giao nhiệm vụ diễn giải. 5/15 file nhắc đọc [`SKILL.md`](../../../universal-software-engineering/SKILL.md#L34-L41) khi mâu thuẫn giữa quy tắc chung và lệ ngôn ngữ.

## Chuẩn mà mọi lá phải theo

[`README.md`](../../../README.md#L20-L28) ràng buộc nội dung lá bằng năm điều, và chúng giải thích vì sao các file ngắn đến thế:

- [`README.md`](../../../README.md#L24) cấm ghi số phiên bản hay cờ chỉ đúng một bản — ngoại lệ duy nhất là PowerShell 5.1 vs 7 và khác biệt engine SQL, tức hai dòng [`powershell.md`](../../../universal-software-engineering/references/powershell.md#L3) và [`sql.md`](../../../universal-software-engineering/references/sql.md#L7).
- [`README.md`](../../../README.md#L25) bắt đúng khuôn ba mảng, nên một lá không có quyền tự cấu trúc lại trừ khi khuôn đó không áp dụng được (case của [`office-automation.md`](../../../universal-software-engineering/references/office-automation.md)).
- [`README.md`](../../../README.md#L26-L28) giữ tên công cụ ở mức ví dụ, cú pháp mới tra lúc chạy, code mẫu chỉ dùng cú pháp ổn định lâu năm.

## Bẫy bảo trì

Thêm ngôn ngữ nghĩa là thêm một lá **và** một dòng bảng route; hai chỗ này nằm ở file khác nhau nên dễ quên một. [`swift.md`](../../../universal-software-engineering/references/swift.md#L6) từng lệch chuẩn ba mảng và đã được sửa về khuôn chung — khi viết lá mới, so với [`go.md`](../../../universal-software-engineering/references/go.md#L9) thay vì tự do bố cục.
