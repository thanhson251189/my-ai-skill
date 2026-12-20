# Kotlin

## Repo tự khai báo ở đâu
`build.gradle.kts` / `build.gradle`, `settings.gradle.kts`, version catalog (`gradle/libs.versions.toml`), wrapper (`gradlew`, `gradlew.bat`), `.editorconfig` (ktlint), `detekt.yml`, `Makefile`, file CI. Ưu tiên wrapper có sẵn trong repo hơn bản cài trên máy, vì wrapper giữ đúng phiên bản Gradle mà dự án nhắm.

Dự án mới tinh chưa có gì để đọc: làm theo bước 3 mục "Cách suy ra lệnh kiểm tra" trong `SKILL.md`.

## Bẫy phải biết
- **Không có wrapper và máy chưa có Gradle/Kotlin:** không tự tải wrapper, không tự cài. File phụ thuộc thư viện thì không biên dịch riêng được — báo chưa build được.
- Formatter/linter (ktlint, ktfmt, detekt) chỉ chạy khi dự án đã cấu hình; không tự tải jar hay hook formatter riêng và không format lại cả cây. Chỉ file vừa sửa.
- Không tự bật `allWarningsAsErrors`, không tự nâng `jvmTarget`/`jvmToolchain` hay language/API version mà dự án đang đặt.
- Dự án Android: build/test cần Android SDK; thiếu là lỗi môi trường, không phải lỗi code. `gradlew test` là unit test trên JVM; test instrumented cần emulator/thiết bị (`connectedAndroidTest`) — không chạy được thì báo riêng.
- `gradlew test` có thể thoát 0 khi không có nguồn test; đó chưa phải đã kiểm thử.

## Lỗi kinh điển
- Không dùng `!!` bừa — NPE lúc chạy; dùng `?.`, `?:`, `require`/`check` kèm thông báo rõ. `lateinit` chỉ khi thực sự khởi tạo sau.
- `val` mặc định; `var` chỉ khi cần đổi.
- Coroutines: dùng scope của dự án; không `GlobalScope`; không `runBlocking` trong coroutine hay trên luồng UI/request; hủy scope đúng chỗ.
- Không `catch (e: Exception) {}` rỗng; bắt exception cụ thể và log kèm ngữ cảnh.
- Tài nguyên đóng được dùng `use { }`.
- Dùng logger/thư viện mà dự án đã có; không tự thêm thư viện log mới.
- Secret đọc từ biến môi trường hoặc cấu hình ngoài git (không commit `local.properties`); không hardcode.
