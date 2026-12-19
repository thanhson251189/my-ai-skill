# Shell / Bash

## Repo tự khai báo ở đâu
`.shellcheckrc`, `.editorconfig` hoặc cấu hình shfmt, `Makefile`, file CI. File `.ps1` không thuộc file này: đọc `references/powershell.md`, không áp dụng shellcheck, shfmt hay shebang bash.

## Bẫy phải biết
- **`shfmt -w` viết lại cả file theo mặc định của nó (tab).** Chỉ dùng cho script mới, hoặc khi repo đã có `.editorconfig` hay cấu hình mà shfmt đang đọc. Script cũ chưa có cấu hình thì không chạy — định dạng lại cả file không liên quan gì đến thay đổi này.
- Với script mới hoặc đã có cấu hình, sau khi chạy `shfmt -w` thì `shfmt -d` phải im và thoát 0. Nếu script cũ lệch style sẵn, `shfmt -d` thoát 1 chỉ là style cũ — báo riêng, không phải fail của thay đổi này.
- `shellcheck` cần binary trên máy; có thì chạy trên đúng file vừa sửa. Thiếu thì đưa lệnh cho người dùng tự chạy và ghi chưa kiểm chứng, không tự cài.
- Bash và POSIX sh không cùng ngôn ngữ: không đổi `#!/bin/sh` sang bash, không thêm `set -euo pipefail` hay `[[ ]]` vào script POSIX sh.

## Lỗi kinh điển
- Script chạy trực tiếp mở đầu bằng `#!/usr/bin/env bash` và `set -euo pipefail` để dừng khi có lỗi, biến chưa gán hoặc lỗi trong pipe. Không thêm khối này vào file được `source`, trừ khi file đó đã dùng.
- `grep` và `diff` trả 1 khi không khớp; chỗ cố ý kiểm tra "không thấy" thì đừng để `set -e` dừng script.
- **Luôn bọc biến trong ngoặc kép:** `"$VAR"`, `"${arr[@]}"` — tránh tách từ và glob khi tên file có khoảng trắng.
- Dùng `$(command)` thay backtick; `[[ ... ]]` thay `[ ... ]` trong bash.
- Dọn file tạm bằng `trap '...' EXIT`.
- Logic xử lý chuỗi/dữ liệu phức tạp thì chuyển sang Python thay vì nhồi vào bash.
