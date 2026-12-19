# SQL / Database

## Repo tự khai báo ở đâu
Không có một linter bắt buộc cho mọi dự án. Đọc những gì dự án đang có: công cụ lint SQL trong config hoặc CI, thư mục migration và runner của nó (`flyway`, `alembic`, `dbmate`, Entity Framework, Prisma, Laravel...), docker-compose hoặc connection string trỏ tới engine nào. Có thì dùng đúng cái đó.

## Bẫy phải biết
- **Khác biệt lớn của SQL là theo engine (PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, Oracle...), không chỉ theo phiên bản.** Đọc engine từ cấu hình dự án; không rõ thì hỏi một câu. Cú pháp đặc thù thì tra tài liệu của engine đang dùng, không chép ví dụ trong file này hay đoán từ engine khác.
- **Không có công cụ lint hay database thật để chạy thử:** đọc lại câu lệnh vừa sửa, kiểm tra tham số hóa và transaction, rồi ghi rõ chưa kiểm chứng được trên database thật.

## Lỗi kinh điển
- **Luôn tham số hóa giá trị** (parameterized query / prepared statement). Không nối chuỗi input người dùng vào câu SQL. Tham số không thay được tên bảng, tên cột hay định danh khác; tên động phải lấy từ allowlist, không nối từ input tự do.
- **Không dùng `SELECT *` để đọc dữ liệu trả về ứng dụng**; liệt kê rõ tên cột để code không vỡ khi schema đổi. `COUNT(*)` và `EXISTS (SELECT 1 ...)` không thuộc lệnh cấm này.
- Thay đổi schema đi qua migration của dự án, không sửa tay trên môi trường thật. Có bước rollback khi việc đó an toàn; không rollback được thì nói rõ vì sao, không bịa bước rollback. Dự án chưa có công cụ migration thì báo, không tự chọn một cái.
- Thêm index theo truy vấn thực tế; chỉ chạy `EXPLAIN` khi đang sửa vì chậm và có database để chạy. Chú ý lỗi N+1 khi truy vấn trong vòng lặp.
- Bọc các thao tác ghi liên quan nhau trong transaction.
- Theo style SQL của dự án; chưa có style thì viết hoa từ khóa (`SELECT`, `INSERT`, `JOIN`, `WHERE`).
