# C / C++

## Repo tự khai báo ở đâu
`CMakeLists.txt`, `Makefile`, `meson.build`, `.vcxproj` / `.sln`, `conanfile.*`, `vcpkg.json`, `.clang-format`, `.clang-tidy`, file CI. Target build và target test của repo là lệnh chuẩn; theo đúng cờ cảnh báo và bộ test repo đang đặt.

Dự án mới tinh chưa có hệ build: hỏi người dùng trước khi tạo CMake/Makefile, không dựng file build chỉ để một lệnh kiểm tra chạy được.

## Bẫy phải biết
- **`clang-format -i` viết lại cả file theo style mặc định của nó (LLVM).** Chỉ format khi đã có `.clang-format` hoặc `_clang-format` ở file hay thư mục cha. Chỉ có binary mà chưa có file cấu hình thì không format. Không truyền `-style=` tự bịa.
- Không có hệ build thì chỉ biên dịch riêng khi file vừa sửa là chương trình độc lập: có `main`, không cần include path hay thư viện của dự án. Đó là lệnh tạm, không ghi vào file build. File không dịch riêng được thì báo chưa có hệ build. Không bịa include path, không bịa test runner.
- Muốn bật cảnh báo cho lệnh tạm: chọn mức cảnh báo cao nhất mà compiler đang dùng hỗ trợ (ví dụ `-Wall -Wextra` với GCC/Clang, `/W4` với MSVC). Không tự bật "coi cảnh báo thành lỗi", không tự đổi bộ lint của dự án.
- Sanitizer chỉ thêm vào lệnh biên dịch tạm của file vừa sửa, và chỉ cờ mà compiler thật sự hỗ trợ; không bảo chắc thì bỏ qua và ghi chưa kiểm chứng. Không ghi cờ sanitizer vào CMake, Makefile hay file build lâu dài.
- Không tự cài clang-format hay clang-tidy cho dự án mới; chỉ dùng khi đã có sẵn.

## Lỗi kinh điển
- **Theo chuẩn ngôn ngữ và chuẩn thư viện mà dự án đang đặt** (cờ `-std` / `/std`); không tự nâng. Dự án mới thì dùng mặc định của compiler và nêu rõ mặc định đó, không tự chọn chuẩn cao nhất.
- Chỉ dùng API thư viện chuẩn mà chuẩn dự án hỗ trợ. Không chắc API đó có từ chuẩn nào thì tra tài liệu của bản đang dùng, đừng đoán — đây là phần thay đổi liên tục nhất.
- **RAII:** smart pointer duy nhất sở hữu mặc định; pointer chia sẻ quyền sở hữu chỉ khi thật sự cần nhiều nơi sở hữu. Raw pointer chỉ để quan sát, không sở hữu; không `new`/`delete` thủ công.
- Ưu tiên container và thuật toán chuẩn thay vì tự viết.
- Với C thuần: kiểm tra giá trị trả về của mọi hàm cấp phát/IO, giải phóng tài nguyên ở một điểm thoát rõ ràng.
