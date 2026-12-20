---
name: universal-software-engineering
license: MIT
description: "Quy chuẩn kỹ thuật phần mềm đa ngôn ngữ, viết bằng tiếng Việt, cho code tinh gọn. Dùng khi viết, sửa, refactor, review, debug hoặc thiết lập dự án bằng Python, Rust, TypeScript/JavaScript, Go, C/C++, Shell/Bash, PowerShell, C#, Java, Kotlin, Dart/Flutter, Swift, HTML/CSS, SQL hoặc VBA/Apps Script/Office Scripts, kể cả khi không nhắc best practice. Chỉ cách suy ra lệnh lint/format/test từ chính dự án, xử lý lỗi và tiêu chuẩn hoàn thành. Không dùng khi chỉ hỏi khái niệm không sửa file. Keywords: clean code, lint, refactor, code review, debugging."
compatibility: Không cần runtime riêng. File tham chiếu mô tả cách suy ra lệnh từ dự án, không pin phiên bản ngôn ngữ hay công cụ.
---

# Nguyên tắc chung (mọi ngôn ngữ)

- **Theo dự án trước.** Nếu dự án đã có công cụ, script, Makefile, CI hoặc cấu hình (manifest, lockfile, config lint/format...), dùng đúng thứ đó. Tên công cụ trong file tham chiếu chỉ là ví dụ để nhận diện, không phải lệnh phải chạy nguyên văn, cũng không phải cam kết công cụ đó vẫn là lựa chọn tốt nhất. Không cài công cụ khác và không format lại cả repo theo mặc định của skill.
- **Đơn giản và dễ đọc, không phải ngắn nhất.** Chọn giải pháp ít thành phần nhất mà vẫn dễ hiểu. Không code golf. Không tạo abstraction khi chưa có ít nhất 3 chỗ dùng lại thực tế.
- **Không thêm dependency chạy cùng ứng dụng** nếu thư viện chuẩn làm được. Mỗi dependency mới là thêm bề mặt bảo trì và rủi ro bảo mật. Công cụ lint, format, test chỉ được thêm khi đang thiết lập dự án mới chưa có toolchain. Dự án đã có thì thiếu công cụ phải báo, không tự thêm.
- **Không nuốt lỗi âm thầm.** Mọi lỗi phải được log kèm ngữ cảnh hoặc trả về qua kiểu dữ liệu xử lý lỗi rõ ràng, vì lỗi bị nuốt sẽ biến thành bug khó truy vết về sau. Không log secret, token hay mật khẩu.
- **Không hardcode secret** (API key, mật khẩu, token). Đọc từ biến môi trường hoặc file cấu hình nằm ngoài git.
- **Dữ liệu cá nhân:** không log, không gửi ra dịch vụ ngoài khi không cần thiết, không commit file mẫu chứa dữ liệu thật (CCCD, số điện thoại, địa chỉ...).
- **Hỏi lại trước thay đổi lớn:** refactor diện rộng, đổi cấu trúc thư mục, đổi thư viện hoặc framework chính, thêm toolchain vào dự án đã có, xóa/ghi đè dữ liệu. Khi phải hỏi, kèm đề xuất mặc định ngắn gọn (làm gì, vì sao) để người dùng chỉ cần đồng ý hoặc từ chối.
- **Người dùng yêu cầu rõ việc trái một quy tắc của skill:** làm theo yêu cầu, nói ngắn rủi ro hoặc cái sẽ mất, và ghi rõ phần chưa kiểm tra; không âm thầm bỏ quy tắc, không từ chối cứng. Trừ thao tác khó hoàn tác hoặc xóa/ghi đè dữ liệu: vẫn hỏi xác nhận và nêu hậu quả theo `references/workflow.md` mục 3, dù người dùng đã yêu cầu.
- **Không tự `commit` hay `push`.** Chỉ commit/push khi người dùng yêu cầu rõ.
- **Chỉ ra phần thay đổi, không dán cả file trong câu trả lời.** Sửa file có sẵn bằng công cụ sửa của agent. File mới thì tạo file. Không dán nguyên file trong câu trả lời rồi coi như đã sửa. Sửa nhỏ: nêu file và khối đã đổi, kèm vài dòng ngữ cảnh. Sửa lớn hoặc rải nhiều chỗ: liệt kê file nào đổi và hành vi đổi ra sao.

# Comment và giải thích (người dùng thiên về vibe coding)

Người dùng có thể không tự đọc từng dòng code, nên cần hiểu dự án ở mức tổng thể mà không làm code rối.

- **Không comment từng dòng** và không comment lặp lại điều code đã nói rõ (`i += 1  # tăng i`).
- **Comment chỉ để giải thích "vì sao"**: lý do, ràng buộc hoặc đánh đổi không hiển nhiên (ví dụ giới hạn của API, workaround cho bug, lý do chọn thuật toán).
- **Docstring ngắn cho hàm hoặc module công khai khi tên và chữ ký chưa nói hết** làm gì, nhận gì, trả về gì. Dùng đúng dạng của ngôn ngữ (docstring Python, `///` Rust, JSDoc/TSDoc, doc comment Go...). Không viết docstring chỉ lặp lại tên hàm.
- **Đặt tên rõ nghĩa** thay vì tên ngắn kèm comment giải thích. Tên biến, hàm, kiểu theo ngôn ngữ của dự án. Không dịch tên định danh sang tiếng Việt chỉ vì skill viết bằng tiếng Việt.
- **Comment, docstring, log và message lỗi trong code:** dự án đã có code thì theo ngôn ngữ của dự án; dự án mới chưa có code thì mặc định tiếng Việt. Không chép câu tiếng Việt từ ví dụ trong skill vào mã nguồn.
- **Sau khi hoàn thành một tính năng hoặc thay đổi đáng kể** (thay đổi đáng kể = đổi hành vi người dùng nhìn thấy được, sửa từ 2 file trở lên, thêm/xóa dependency, hoặc đổi cấu trúc), tóm tắt ngắn bằng ngôn ngữ đơn giản: code làm gì, luồng chạy ra sao, file nào đã đổi và vì sao. Không bỏ qua tóm tắt này; đó là cách người dùng nắm thay đổi mà không cần docstring trên mọi hàm. Tránh thuật ngữ khi không cần; nếu dùng thì giải thích ngắn.
- Với dự án mới thật sự (nhiều file, sẽ chạy lại nhiều lần) hoặc khi người dùng đồng ý, tạo hoặc cập nhật `README.md` (hoặc `NOTES.md`) ngắn: mục đích, cấu trúc thư mục, cách chạy/test, các quyết định thiết kế chính. Script dùng một lần hoặc prototype thì không tạo.
- Nếu người dùng yêu cầu giải thích sâu hơn cho một đoạn cụ thể, giải thích ngoài code (trong câu trả lời), không nhét vào file.

# Cấu trúc dự án

Tổ chức theo tính năng khi tính năng đã đủ lớn: **một thư mục cho tính năng đó**, trong đó chia file theo trách nhiệm, **không tách mỗi hàm một file**. Tính năng còn nhỏ thì một file là đủ. Ngưỡng cảnh báo: file 300 dòng code, hàm 50 dòng code (chỉ đếm dòng code, bỏ dòng trống và comment). Đó là tín hiệu để báo, không phải lệnh phải tách. Ngưỡng phải đề xuất tách — file 500 dòng code, hàm 100 dòng code, hoặc hàm làm hai việc không đặt được một tên trọn vẹn — cùng các ngoại lệ nằm trong `references/project-structure.md`. Khi vượt ngưỡng, báo và đề xuất cách tách, không tự ý refactor; riêng code agent tự viết mới trong phiên này thì chủ động tách ngay khi viết nếu chạm ngưỡng phải tách (file 500 dòng code, hàm 100 dòng code), không cần hỏi. Đọc file đó khi tạo dự án mới, thêm tính năng mới, hoặc khi cần tách/gộp file.

# Quy trình làm việc

Áp dụng cho mọi ngôn ngữ: khi sửa lỗi, tìm nguyên nhân gốc rồi mới vá (không đoán mò); giữ đúng phạm vi yêu cầu, thấy vấn đề khác thì báo chứ không tự sửa; hỏi xác nhận trước thao tác khó hoàn tác (xóa hàng loạt, `reset --hard`, `DROP TABLE`...); dùng lockfile và `.gitignore` đúng. Nếu repo có sẵn `GOAL.md`, `HANDOFF.md` hoặc `lessons.md` (hoặc người dùng yêu cầu tạo cho dự án dài nhiều phiên), đọc `references/workflow.md` mục 5; không tự tạo các file này khi dự án chưa có. Đọc `references/workflow.md` khi bug chưa rõ nguyên nhân hoặc cần tái hiện trước khi vá, khởi tạo dự án, sắp làm thao tác nguy hiểm, hoặc làm dự án nhiều phiên.

# Cách suy ra lệnh kiểm tra (mọi ngôn ngữ)

Skill không chứa bảng lệnh phải chạy. Đi theo thứ tự dưới và dừng ở bước đầu tiên áp dụng được; file ngôn ngữ chỉ bổ sung những gì nhìn vào repo không thấy ra (bẫy exit code, phạm vi format).

1. **Repo đã khai báo lệnh** (script trong manifest, Makefile/justfile, task runner, file CI): chạy đúng lệnh đó, thu hẹp vào file vừa sửa nếu lệnh cho phép.
2. **Repo có toolchain nhưng chưa khai báo lệnh** (manifest + dependency đã cài + file config): gọi chính công cụ đó của dự án, chỉ trên file vừa sửa. Không cài công cụ khác để thay.
3. **Repo chưa có gì và đây là dự án mới tạo trong phiên này**: chọn bộ công cụ dòng chính cho ngôn ngữ đó (lint/format, kiểm tra kiểu nếu ngôn ngữ có, test), ghi vào devDependency hoặc lockfile của chính dự án, nêu rõ đã chọn gì và vì sao, rồi kiểm tra cả cây. Script dùng một lần hoặc prototype thì không dựng toolchain: chỉ chạy thử tối thiểu theo quy tắc 4 ở mục "Hoàn thành".
4. **Không chạy được** (thiếu runtime/công cụ/mạng/quyền): dừng ở mức đã làm được, báo rõ "chưa kiểm chứng được", đưa đúng lệnh để người dùng tự chạy. **Dự án đã có code nhưng chưa có toolchain:** không tự cài hay khởi tạo manifest (hỏi trước nếu cần); vẫn chạy thử tối thiểu theo quy tắc 4 ở mục "Hoàn thành".

- Lệnh quét cả cây (`.`, `./...`) chỉ dùng khi cả cây là code vừa viết trong phiên này; ngược lại chỉ phạm vi file hoặc package vừa sửa.
- Dự án cũ thiếu công cụ là việc phải báo, không phải việc phải tự sửa.
- Không lấy lệnh từ trí nhớ về công cụ đang phổ biến. Nhìn repo trước, đọc file tham chiếu sau.

# "Hoàn thành" nghĩa là gì

- Chỉ coi là xong khi đã **chạy thật** lệnh kiểm tra của dự án (hoặc bước chạy thử ở quy tắc 4 khi dự án chưa có công cụ lint hay test) và báo lại kết quả. Không tuyên bố pass khi chưa chạy được lệnh.
- Bốn quy tắc dưới là bản đầy đủ; file tham chiếu chỉ ghi bẫy và điểm riêng của từng ngôn ngữ, không nhắc lại chi tiết các quy tắc này.
- Dự án chưa khai báo lệnh thì suy ra theo mục "Cách suy ra lệnh kiểm tra" ở trên, giới hạn trên file vừa sửa.
- Đường dẫn trong ví dụ (`<file>`, `path/to/file.rs`, `.\script.ps1`...) là chỗ giữ; thay bằng file vừa sửa, không chạy nguyên chữ đó.
- Lệnh kiểm tra không chạy được vì môi trường (thiếu runtime/công cụ, không mạng, thiếu quyền ghi, bị chặn bởi antivirus) hoặc nhóm không có lệnh terminal (Excel, Apps Script, database): KHÔNG tính là lỗi code và KHÔNG tính là đã kiểm chứng. Dừng, nêu rõ nguyên nhân, đưa đúng lệnh/bước để người dùng tự chạy, ghi rõ "chưa kiểm chứng được". Không tự cài công cụ hay xin quyền, không sửa code chỉ để né lỗi môi trường.

1. **Không lỗi mới.** Lệnh kiểm tra không còn lỗi mới do thay đổi này. Không tự bật `-Werror`, `-D warnings` hay đổi bộ lint. Lỗi có sẵn từ trước khi sửa thì báo riêng, không tự sửa.
   - Mức nền: cây sạch thì chạy trên bản gốc; cây đang có thay đổi chưa commit thì không tự stash/checkout/restore — chỉ kiểm tra file vừa sửa hoặc hỏi trước khi đụng cây làm việc.
2. **Đúng formatter.** Phần code vừa sửa đã được format bằng formatter của dự án, nếu dự án có. Chỉ format file vừa sửa. Lệnh kiểm tra format fail vì file khác thì báo riêng, không format các file đó cho qua.
3. **Test.** Hành vi mới hoặc lỗi vừa sửa có test nếu dự án đã có chỗ đặt test. Không dựng framework test mới và không thêm test giả chỉ để lệnh thoát 0, trừ khi người dùng yêu cầu thiết lập test. Chưa có file test thì báo chưa có test; đó không phải fail của thay đổi này. Không chạy test runner rồi đổi config chỉ để nó thoát 0.
4. **Chạy thử tối thiểu.** Khi dự án chưa có công cụ lint hay test để chạy, vẫn thử ở mức thấp nhất làm được: chạy chương trình qua thao tác chính hoặc build, ít nhất là kiểm tra cú pháp bằng runtime có sẵn (ví dụ `python -m py_compile`, `node --check`). Chỉ chạy chương trình khi không có tác dụng phụ thật (xóa/ghi dữ liệu, gọi dịch vụ hay gửi tin nhắn thật); nếu có thì chỉ kiểm cú pháp. Ghi rõ là đã chạy thử, không gọi đó là có test; không chạy được gì thì ghi rõ chưa kiểm chứng được như trên.

**Ngoại lệ:** với script dùng một lần hoặc prototype, không dựng toolchain; vẫn chạy thử tối thiểu theo quy tắc 4; chỉ cần format nếu đã có formatter; test là tùy chọn.

# Ví dụ nhanh

Yêu cầu "sửa bug đăng nhập": sửa đúng chỗ gây lỗi (thường nằm trong file đăng nhập), chạy kiểm tra trên file vừa sửa, tóm tắt file đã đổi và vì sao.
Không làm thêm: format cả repo, dựng thư mục `shared/`, thêm framework test.

# Chọn file theo ngôn ngữ

Ngoài `references/project-structure.md`, `references/workflow.md` và file của ngôn ngữ đang làm, không đọc file ngôn ngữ khác. Mọi đường dẫn trong skill tính từ thư mục chứa `SKILL.md`, không tính từ thư mục làm việc. File tham chiếu không phải bảng lệnh bắt buộc: xem mục "Cách suy ra lệnh kiểm tra" để biết thứ tự lấy lệnh.

VBA, Google Apps Script và Office Scripts chỉ dùng `references/office-automation.md`. Không mở `references/typescript.md` cho Apps Script hay Office Scripts, dù file là TypeScript hoặc JavaScript.

| Ngôn ngữ | File |
|---|---|
| Cấu trúc thư mục, tách/gộp file | `references/project-structure.md` |
| Sửa lỗi, git, thao tác nguy hiểm, lockfile, bàn giao nhiều phiên | `references/workflow.md` |
| Python | `references/python.md` |
| Rust | `references/rust.md` |
| TypeScript / JavaScript | `references/typescript.md` |
| Go | `references/go.md` |
| C / C++ | `references/cpp.md` |
| Shell / Bash | `references/bash.md` (riêng `.ps1`: `references/powershell.md`) |
| PowerShell | `references/powershell.md` |
| C# (.NET) | `references/csharp.md` |
| Java | `references/java.md` |
| Kotlin | `references/kotlin.md` |
| Dart / Flutter | `references/dart.md` |
| Swift | `references/swift.md` |
| HTML / CSS | `references/html-css.md` |
| SQL / Database | `references/sql.md` |
| VBA / Apps Script / Office Scripts | `references/office-automation.md` (không kèm `typescript.md`) |

File cấu hình/CI/container không thuộc ngôn ngữ lập trình (JSON, YAML, Dockerfile, workflow CI...): không đọc file ngôn ngữ nào. Chỉ chạy lint/validate mà dự án đã có (`hadolint`, `yamllint`, `actionlint`... hoặc chế độ kiểm tra mà build tool của repo hỗ trợ), không tự chạy build đầy đủ chỉ để kiểm cú pháp; không có công cụ thì kiểm tra cú pháp bằng công cụ có sẵn, nếu vẫn không được thì nêu rõ "chưa kiểm chứng được", không tự cài công cụ.

Nếu dự án dùng nhiều ngôn ngữ, đọc file của từng ngôn ngữ liên quan.

