# HTML / CSS

## Repo tự khai báo ở đâu
`package.json` (scripts, devDependencies: Prettier, stylelint, htmlhint...), `biome.json`, `.prettierrc*`, config stylelint (`.stylelintrc*`, `stylelint.config.*`), `.htmlhintrc`, `.editorconfig`, `postcss.config.*`, `Makefile`, file CI. Repo dùng gì thì theo đúng cái đó.

Vài file `.html`/`.css` tĩnh không có toolchain: không dựng bộ công cụ chỉ để kiểm tra — kiểm bằng trình duyệt, không mở được thì ghi "chưa kiểm chứng được".

## Bẫy phải biết
- Formatter (Prettier...) và chế độ tự sửa của linter (`stylelint --fix`...) ghi lại cả file; chỉ chạy trên file vừa sửa, chỉ khi dự án đã có cấu hình hoặc đang tạo dự án mới.
- HTML/CSS không có test runner mặc định; không dựng test chỉ để có lệnh.

## Lỗi kinh điển
- Không chèn dữ liệu người dùng vào HTML bằng chuỗi hay `innerHTML` khi chưa escape (XSS).
- Thẻ đúng ngữ nghĩa (`button`, `nav`, `main`, `label`...) thay vì dùng toàn `div`/`span`; không quên `alt` cho ảnh (ảnh trang trí thì `alt=""`).
- `label` gắn với input (`for`/bọc input); chọn đúng `type` cho input.
- Tránh `!important` và inline style; class rõ nghĩa, selector ngắn gọn; dùng biến CSS theo chuẩn dự án.
- Không để secret hay API key trong HTML/CSS/JS trình duyệt — mọi thứ phía client đều lộ.
- Giữ accessibility cơ bản: tương phản màu, focus nhìn thấy được, dùng được bằng bàn phím.
