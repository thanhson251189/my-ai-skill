# TypeScript / JavaScript

## Repo tự khai báo ở đâu
`package.json` (scripts + devDependencies), lockfile, `tsconfig.json` / `jsconfig.json`, config lint và format (`biome.json`, `eslint.config.*`, `.eslintrc*`, `.prettierrc`...), `Makefile`, file CI. Repo dùng gì thì theo đúng cái đó, kể cả khi khác ví dụ dưới đây.

Dự án mới tinh chưa có gì để đọc: làm theo bước 3 mục "Cách suy ra lệnh kiểm tra" trong `SKILL.md`. Thường cần ba mảnh — lint/format (một hoặc hai gói), kiểm tra kiểu, test runner. Ví dụ đang phổ biến: Biome cho lint+format, hoặc ESLint + Prettier; `tsc --noEmit` cho kiểu; Vitest, Jest hay `node:test` cho test. Repo đã chọn pnpm/yarn/bun thì dùng đúng trình quản lý đó, không gọi `npm`.

## Bẫy phải biết
- **Không dùng `npx` để tải tạm gói ngoài lockfile.** Gọi binary đã cài trong dự án (`node_modules/.bin/...` hoặc lệnh exec của trình quản lý gói mà repo dùng).
- **Test runner có thể thoát khác 0 khi chưa có file test.** Báo chưa có test; không bật cờ "pass when no tests" cho qua.
- **Lint/format có thể in cảnh báo dù thoát 0.** Cảnh báo do thay đổi này thì sửa, cảnh báo có sẵn thì báo riêng; không tự bật cờ biến warning thành error.
- `tsc` chỉ chạy khi đã có `tsconfig.json`. Chưa có thì đó không phải lỗi code. Dự án JavaScript thuần thì không cài TypeScript, không chạy `tsc`, không tự thêm.
- Thư mục cha đã có `package.json` mà đây là package riêng: tạo manifest tại thư mục project trước, để dependency không ghi vào package cha.
- Dự án TypeScript mới: tạo `tsconfig.json` ngắn (`strict` bật, `target`/`module` khớp nơi chạy, include đúng thư mục code) rồi mới kiểm tra; không dán file mẫu dài do `tsc --init` sinh ra.

## Lỗi kinh điển
- **Không dùng `any`** trừ khi người dùng yêu cầu rõ; dùng `unknown` rồi thu hẹp kiểu khi chưa rõ dữ liệu. `any` xóa toàn bộ lợi ích của TypeScript.
- `const` mặc định; `let` chỉ khi giá trị thật sự cần đổi; không dùng `var`.
- Xử lý bất đồng bộ bằng `async/await`, tránh chuỗi `.then()` lồng sâu; luôn xử lý lỗi của Promise (`try/catch` hoặc `.catch`).
- Validate dữ liệu từ bên ngoài (API, input, JSON) tại biên hệ thống, không tin kiểu khai báo.
- Dự án đã có thì không tự bật `strict` nếu việc đó làm vỡ file không liên quan.
- Không commit secret; đọc từ biến môi trường.
