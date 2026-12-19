# Rust

## Repo tự khai báo ở đâu
`Cargo.toml` (workspace, `[lints]`, `[features]`, `edition`), `rustfmt.toml`, `clippy.toml`, `rust-toolchain.toml` (bản mà dự án nhắm — đọc để biết, không tự đổi), `Makefile`, file CI.

Dự án mới tinh: cần `Cargo.toml` trước khi chạy kiểm tra. Chưa có thì init trong chính thư mục dự án (`cargo init`); `cargo new` tạo thêm thư mục con, chỉ dùng khi package phải nằm trong thư mục mới. Chưa có tên package thì hỏi một câu, không bịa.

## Bẫy phải biết
- **`cargo fmt` format cả package, kể cả khi truyền đường dẫn file sau `--`.** Chỉ dùng khi cả cây thuộc phạm vi thay đổi. Muốn chỉ sửa file lá: `rustfmt --edition <edition ghi trong Cargo.toml> path/to/file.rs`.
- **Thiếu `--edition` thì `rustfmt` dùng edition mặc định cũ và có thể sửa sai file.** Luôn lấy edition từ `Cargo.toml`.
- `rustfmt` đi theo khai báo `mod`: sửa file chạm vào file gốc thì file con bị format theo là tất yếu — phải báo, không im lặng.
- Chỉ phát hiện mà không ghi: `cargo fmt --check`.
- **`cargo test` thoát 0 khi crate không có test**; đó chưa phải đã kiểm thử.
- `cargo clippy` bỏ qua code trong `#[cfg(test)]` nếu thiếu `--all-targets`.
- Thiếu component (clippy/rustfmt): báo và bỏ qua lệnh đó, không tự chạy `rustup component add`.

## Lỗi kinh điển
- **Không `.unwrap()` trong mã chạy chính** — panic làm sập chương trình khi gặp dữ liệu bất ngờ. Dùng `?`, pattern matching, hoặc `.expect("lý do không thể tới đây")`. Trong test thì unwrap thoải mái.
- Xử lý lỗi bằng `Result` và kiểu lỗi sẵn có của crate. Chỉ crate lỗi chuyên dụng (`anyhow` cho app/CLI, `thiserror` cho thư viện) khi lỗi cần ngữ cảnh hay kiểu riêng mà thư viện chuẩn làm code rối hơn, và chỉ khi được phép thêm dependency.
- Ưu tiên mượn (`&str`, `&[T]`) thay vì `.clone()` không cần thiết.
- Tránh generic/trait/lifetime phức tạp khi kiểu cụ thể là đủ; chỉ trừu tượng hóa khi có từ 3 trường hợp dùng thật.
- `unsafe` chỉ khi thật sự cần, kèm comment `// SAFETY:` giải thích vì sao an toàn.
