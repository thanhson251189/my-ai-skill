# Python

## Repo tự khai báo ở đâu
`pyproject.toml`, `setup.py`, `requirements*.txt`, lockfile của trình quản lý môi trường, `setup.cfg`, `tox.ini`, `.pre-commit-config.yaml`, `Makefile`, file CI. Có ở đâu thì dùng đúng thứ đó, kể cả khi khác ví dụ dưới đây.

Dự án mới tinh chưa có gì để đọc: làm theo bước 3 mục "Cách suy ra lệnh kiểm tra" trong `SKILL.md`. Thường cần bốn mảnh — trình quản lý môi trường/dependency, một công cụ lint (gộp được format thì tốt), một trình kiểm tra kiểu, và một test runner. Ví dụ đang phổ biến: `uv` + `ruff` + `pyright` + `pytest`, hoặc `poetry` + `black` + `mypy`. `venv` + pip chỉ khi không cài được công cụ kia.

## Bẫy phải biết
- **Test runner thoát khác 0 khi không thu thập được test** (pytest thoát 5 khi chưa có file test). Chưa có file test thì báo chưa có test; đó không phải fail của thay đổi này. Không thêm `addopts` hay cấu hình chỉ để lệnh thoát 0.
- Type hint chỉ có giá trị khi có trình kiểm tra kiểu thật sự chạy; hint không có công cụ kiểm tra thì chỉ là chú thích.
- Thư mục cha đã có `pyproject.toml` mà đây là project riêng: chạy lệnh trong thư mục project, không init hay thêm dependency ở thư mục cha.
- Cài công cụ thì ghi vào dependency (dev) của chính dự án rồi chạy từ môi trường đó, không dùng bản cài tạm nằm ngoài lockfile.
- Dự án đã có code mà thiếu công cụ: báo thiếu, hỏi trước khi khởi tạo manifest hay cài toolchain. Quét cả cây chỉ khi cả cây là code vừa viết trong phiên này.

## Lỗi kinh điển
- **Bắt exception cụ thể**, không dùng `except:` trần hay `except Exception: pass` — lỗi thật bị che sẽ thành bug khó truy vết về sau.
- Không dùng giá trị mặc định có thể thay đổi (`def f(x=[])`); dùng `None` rồi khởi tạo trong hàm.
- Đường dẫn qua `pathlib.Path`, không nối chuỗi thủ công.
- Log bằng module `logging`, không `print()` trong mã ứng dụng (`print` chỉ chấp nhận trong script nhỏ hoặc output CLI có chủ đích).
- Type hint cho hàm mới và hàm vừa sửa (tham số và kiểu trả về); không thêm hint hàng loạt cho hàm không đụng tới. Script một lần hoặc prototype không bắt buộc.
- Cấu hình và secret đọc từ biến môi trường, không hardcode.
