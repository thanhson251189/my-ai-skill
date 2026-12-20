# Swift

## Repo tự khai báo ở đâu
`Package.swift` (SwiftPM), `.xcodeproj` / `.xcworkspace`, `Podfile`, `Package.resolved`, `.swift-format`, `.swiftlint.yml`, `Makefile`, file CI. Dự án mới tinh: `swift package init` cho package SwiftPM; chưa có tên package thì hỏi một câu, không bịa.

Build app iOS/macOS và `xcodebuild` chỉ chạy trên macOS có Xcode. Máy không có (kể cả Windows/Linux) là lỗi môi trường: ghi "chưa kiểm chứng được", đưa lệnh để người dùng tự chạy.

## Bẫy phải biết
- SwiftFormat/SwiftLint chỉ chạy khi dự án đã cấu hình; không tự cài, không format cả cây — chỉ file vừa sửa.
- SwiftPM (`swift build`, `swift test`) cần `Package.swift`. Repo chỉ có `.xcodeproj` thì không tự tạo `Package.swift`.
- **File `.swift` mới trong dự án `.xcodeproj` có thể chưa được thêm vào target nên không được build** (Xcode mới có thể tự nhận, nhưng chưa chắc mọi dự án): báo người dùng thêm file vào target trong Xcode.
- Không tự sửa file `.xcodeproj`/`.pbxproj` bằng tay hay tự đổi deployment target/language version của dự án.
- Không xóa hoặc bỏ qua `Package.resolved` nếu dự án đang giữ nó trong git.
- Chưa có test thì báo chưa có test; đó chưa phải đã kiểm thử — không dựng test mới chỉ để có lệnh chạy.

## Lỗi kinh điển
- Hạn chế `!` (force unwrap) và `try!` — crash lúc chạy; dùng `if let`/`guard let`/`??` và `do/catch`.
- Closure được lưu lại hoặc sống lâu hơn phạm vi gọi và có thể tạo vòng tham chiếu tới `self` thì dùng `[weak self]`; closure chạy ngay trong hàm thì không cần.
- Không `catch {}` rỗng; bắt error cụ thể và log kèm ngữ cảnh.
- `struct` mặc định (value semantics); `class` khi cần tham chiếu/identity hoặc interop Objective-C.
- Không chặn main thread bằng I/O nặng; cập nhật UI trên main actor.
- Hủy observer/timer trong `deinit`.
- Dùng logger sẵn có (OSLog/thư viện dự án); không print trong mã ship.
- Secret đọc từ cấu hình ngoài git; không hardcode.
