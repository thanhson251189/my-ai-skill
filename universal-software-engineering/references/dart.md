# Dart / Flutter

## Repo tự khai báo ở đâu
`pubspec.yaml` (dependencies, dev_dependencies, ràng buộc `environment: sdk`), `pubspec.lock`, `analysis_options.yaml` (bộ lint include `flutter_lints` hay tự định nghĩa), `build.yaml`, thư mục nền tảng (`android/`, `ios/`...), `Makefile`, file CI. Đã có lệnh của dự án thì chạy lệnh đó.

Dự án mới tinh chưa có gì để đọc: làm theo bước 3 mục "Cách suy ra lệnh kiểm tra" trong `SKILL.md`. Chưa có `pubspec.yaml` thì tạo khung bằng `dart create` (Dart thuần) hoặc `flutter create` (Flutter); chưa có tên project thì hỏi một câu, không bịa. Bộ kiểm tra thường dùng: `dart format`, `flutter analyze` (hoặc `dart analyze`), `flutter test` (hoặc `dart test`).

## Bẫy phải biết
- **`dart format` ít tùy chọn style và format cả thư mục nếu trỏ vào thư mục.** Chỉ trỏ đúng file vừa sửa. Muốn chỉ kiểm tra: `dart format --output=none --set-exit-if-changed <file>`. File cũ lệch style sẵn thì không format lại cả file — báo riêng.
- **`dart analyze` và `flutter analyze` xử lý mức info khác nhau:** `dart analyze` thoát 0 khi chỉ còn info (lint), còn `flutter analyze` mặc định coi info là lỗi. Đọc output, đừng chỉ nhìn exit code. `flutter analyze` phân tích cả package; `dart analyze <file>` giới hạn được theo file. Không tự thêm cờ đổi mức fatal hay bật thêm rule trong `analysis_options.yaml`.
- **Golden test lệch thì không tự chạy `--update-goldens` cho qua** — cập nhật golden là quyết định của người dùng, không phải cách làm test xanh.
- Thiếu thư mục `test/` thì lệnh test báo lỗi cấu trúc, không phải lỗi code; không tự thêm package test hay framework test mới.
- `flutter build` cho Android/iOS cần Android SDK/Xcode; thiếu là lỗi môi trường, không phải lỗi code — ghi chưa kiểm chứng được.
- Chạy lệnh trong thư mục có `pubspec.yaml`. Thư mục cha đã có `pubspec.yaml` mà đây là package riêng thì thao tác trong thư mục project, không ghi dependency vào package cha.

## Lỗi kinh điển
- Null safety: hạn chế `!` và `late` — một `!` trên null làm app crash lúc chạy; kiểm tra null rõ ràng (`?`, `??`, `if (x != null)`).
- Dùng `const` constructor/widget khi có thể để đỡ rebuild.
- Không dùng `BuildContext` sau `await` khi chưa kiểm tra `mounted` (trong State) hoặc `context.mounted`.
- Giải phóng controller (`TextEditingController`, `ScrollController`, `AnimationController`...) và hủy subscription trong `dispose()`.
- `build()` phải nhanh và không có tác dụng phụ; không gọi API/I/O nặng hay `async` trực tiếp trong `build()`.
- Không bỏ lửng Future có lỗi; xử lý bằng `try/catch` hoặc `.catchError`.
- Quản lý state theo giải pháp dự án đang dùng (Provider, Riverpod, Bloc...); không tự thêm framework state mới.
- Không dùng `print()` trong mã ứng dụng; dùng logger của dự án. Secret đọc từ biến môi trường lúc build (`--dart-define`...) hoặc file cấu hình ngoài git; không hardcode.
