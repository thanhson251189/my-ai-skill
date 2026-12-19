# C# (.NET)

## Repo tự khai báo ở đâu
File solution/project (các tên `.sln`, `.slnx`, `.csproj`... — đọc cái repo đang có), `Directory.Build.props`, `.editorconfig`, `Makefile`, file CI. Đã khai báo lệnh build/test thì chạy lệnh đó.

## Bẫy phải biết
- **Thư mục có nhiều solution/project thì `dotnet build`/`dotnet test` fail vì không xác định được đích** (MSB1011): chỉ định đúng file liên quan, không rõ thì hỏi.
- **`dotnet test` thoát 0 không chứng minh có test đã chạy.** Chỉ coi là đã kiểm thử khi dự án có project test.
- **`dotnet format` không có `.editorconfig` sẽ dùng bộ mặc định và có thể sửa style cả file.** Luôn giới hạn phạm vi đúng file vừa sửa và chạy ở chế độ chỉ kiểm tra trước (`dotnet format whitespace --include <file> --verify-no-changes`, truyền thêm file solution/project nếu thư mục có nhiều đích; bỏ `--verify-no-changes` khi thật sự muốn sửa). Không chạy toàn project.
- Target `style` và `analyzers` của `dotnet format` chỉ chạy khi dự án đã cấu hình rule (`.editorconfig` hoặc analyzer); thiếu cấu hình thì chỉ dùng `whitespace` trên file vừa sửa.
- Không tự bật `TreatWarningsAsErrors`. `Nullable` chỉ bật cho dự án mới; dự án đã có thì không tự bật nếu làm vỡ file không liên quan.

## Lỗi kinh điển
- I/O bằng `async/await`; không chặn bằng `.Result` hay `.Wait()`.
- `ConfigureAwait(false)` trong thư viện dùng chung; không cần trong ASP.NET Core, và không dùng trong UI khi đoạn sau cần quay lại UI thread.
- `using` hoặc `await using` cho đối tượng giải phóng tài nguyên được (`IDisposable`/`IAsyncDisposable`).
- Không để `catch {}` rỗng; bắt exception cụ thể và log kèm ngữ cảnh.
- Dùng logger mà host đã có sẵn; không tự thêm thư viện log mới.
- Secret và connection string đọc từ biến môi trường hoặc user-secrets; không hardcode.
