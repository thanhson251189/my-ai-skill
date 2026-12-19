# Go

## Repo tự khai báo ở đâu
`go.mod` (module path và directive phiên bản), `go.sum`, config linter (`.golangci.yml`, `.golangci.toml`...), `Makefile`, file CI. Repo đã cấu hình linter thì chạy lệnh của repo; chưa cấu hình thì không tự thêm bộ lint.

Dự án mới tinh: chưa có `go.mod` thì init module trong chính thư mục dự án, chưa có module path thì hỏi một câu, không bịa. **Không init module trong repo đã có code chỉ để một lệnh kiểm tra chạy được** — trường hợp đó báo rõ, không né lỗi bằng cách tạo file.

## Bẫy phải biết
- **`gofmt -l` in tên file nhưng luôn thoát mã 0.** Kết luận fail khi nó in ra đường dẫn, không đọc exit code.
- **`go test` thoát 0 khi package không có file test**; đó chưa phải đã kiểm thử.
- `go vet` và `go test` cần module hợp lệ; thiếu `go.mod` là thiếu cấu trúc dự án, không phải lỗi code.
- Code có goroutine: chạy thêm chế độ race detector trên package vừa sửa nếu toolchain chạy được; không chạy được (thiếu C compiler, nền tảng không hỗ trợ) thì báo và bỏ qua.
- Phạm vi: chỉ kiểm tra file/package vừa sửa (`./path/to/package`). Quét cả cây (`gofmt -w .`, `go test ./...`) chỉ khi cả cây là code vừa tạo trong phiên này. Không chạy `gofmt -w .` trên repo đã có code.

## Lỗi kinh điển
- **Kiểm tra lỗi tường minh ngay sau lời gọi và bọc ngữ cảnh:**
  ```go
  if err != nil {
      return fmt.Errorf("read config: %w", err)
  }
  ```
- `defer` giải phóng tài nguyên ngay sau khi khởi tạo thành công (đóng file, unlock mutex, đóng response body).
- Giữ interface nhỏ và định nghĩa ở nơi sử dụng, không ở nơi cài đặt.
- Ưu tiên table-driven tests cho kiểm thử đơn vị khi dự án đã có test.
