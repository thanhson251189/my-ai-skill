# Java

## Repo tự khai báo ở đâu
`pom.xml`, `build.gradle` / `build.gradle.kts`, wrapper của build tool (`mvnw`, `gradlew`; trên Windows là `mvnw.cmd`, `gradlew.bat`), `.editorconfig`, `settings.gradle` / `settings.gradle.kts`, file CI. Ưu tiên wrapper có sẵn trong repo hơn bản cài trên máy, vì wrapper giữ đúng build tool mà dự án nhắm.

## Bẫy phải biết
- **Không có wrapper và máy chưa có build tool:** không tự tải wrapper, không tự cài build tool. Nếu file vừa sửa là chương trình độc lập không phụ thuộc thư viện thì dịch riêng bằng `javac`, rồi báo rõ chưa build được toàn dự án.
- Build tool đã cấu hình formatter (Spotless, fmt-maven-plugin, ...) thì chạy task của dự án (vd. `spotless:check`, `spotlessCheck`), không gọi formatter trực tiếp và không tự tải jar của formatter.
- Nếu repo đã sẵn có formatter và gọi trực tiếp: chạy ở chế độ chỉ báo file khác định dạng trước, chỉ ghi file khi thật sự muốn sửa, và chỉ trên file vừa sửa. Không format lại cả cây.
- Checkstyle, PMD, và framework test chỉ dùng khi dự án đã cấu hình; không tự dựng framework test (JUnit...).
- Không tự nâng bản bytecode/release mà dự án đang đặt (`--release`, `sourceCompatibility`, `targetCompatibility`).

## Lỗi kinh điển
- `try-with-resources` cho tài nguyên đóng được (`AutoCloseable`).
- Không nuốt exception (`catch (Exception e) {}` rỗng hoặc bỏ qua); log hoặc ném lại kèm ngữ cảnh.
- Dùng thư viện log mà dự án đã dùng (SLF4J facade phổ biến); không tự thêm thư viện log mới.
- `Optional` cho giá trị trả về của API công khai; không dùng cho field hay tham số.
- Tiền bằng `BigDecimal`; ngày tháng bằng `java.time`, không dùng `Date`/`Calendar`.
- Đọc/ghi file với encoding tường minh (UTF-8), không dựa encoding mặc định của máy.
