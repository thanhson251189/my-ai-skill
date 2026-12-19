# Office Automation (VBA / Google Apps Script / Office Scripts)

Nguyên tắc chung: **đọc và ghi dữ liệu theo lô (mảng trong bộ nhớ)**, không thao tác từng ô trong vòng lặp. Mỗi lần gọi qua lại với bảng tính rất chậm.

API của ba nền tảng này khác nhau và đổi theo nền tảng chứ không theo phiên bản ngôn ngữ: không chắc một phương thức có tồn tại trên nền tảng đang chạy không thì tra tài liệu chính thức của nền tảng đó, đừng đoán từ nền tảng kia hay từ TypeScript/JavaScript thường. Ví dụ dưới đây là cú pháp nền tảng đã ổn định lâu năm.

## Kiểm tra trước khi báo hoàn thành
Nhóm này không có lệnh terminal bắt buộc, nên không tự bịa ra một lệnh. Chạy được ứng dụng thì làm bước kiểm tra tương ứng trước khi báo xong; không mở được thì đưa đúng bước dưới đây để người dùng tự chạy và ghi rõ "chưa kiểm chứng được" (xem mục "Hoàn thành" của `SKILL.md`).

- **VBA:** trong trình soạn VBA, chạy Debug > Compile VBAProject. Hết lỗi biên dịch mới đạt. Sau đó chạy macro trên bản sao của workbook, không chạy trên file gốc.
- **Google Apps Script:** lưu trong trình soạn để hiện lỗi cú pháp, rồi chạy hàm trên bản sao của spreadsheet. Dự án đã có công cụ CLI riêng (đồng bộ code, chạy test) thì dùng lệnh của dự án, không tự cài thêm.
- **Office Scripts:** chạy script trên bản sao của workbook trong Excel trên web. Không áp dụng Debug > Compile của VBA cho Apps Script hay Office Scripts.

## VBA
- Luôn có `Option Explicit` ở đầu module.
- Không dùng `.Select` / `.Activate`; thao tác trực tiếp trên đối tượng Range/Worksheet.
- Đọc cả vùng vào mảng (`arr = rng.Value`), xử lý trong bộ nhớ, rồi ghi lại một lần. Một ô thì `rng.Value` là giá trị đơn, không phải mảng. Chỉ gán thẳng vào mảng khi vùng có từ hai ô; một ô thì bọc thành mảng trước khi xử lý chung.
- Tắt cập nhật màn hình khi chạy: lưu giá trị cũ của `Application.ScreenUpdating`, gán `False`, rồi khôi phục đúng giá trị cũ kể cả khi có lỗi. Không gán cứng `True` lúc kết thúc, vì caller có thể đang tắt màn hình. Phải `Exit Sub` trước nhãn lỗi, không để nhãn nằm ngay dưới code thành công:
  ```vb
  Dim previousUpdating As Boolean
  previousUpdating = Application.ScreenUpdating
  Application.ScreenUpdating = False
  On Error GoTo CleanFail
  ' ...
  Application.ScreenUpdating = previousUpdating
  Exit Sub
CleanFail:
  Application.ScreenUpdating = previousUpdating
  Err.Raise Err.Number, Err.Source, Err.Description
  ```
  Trong `Function` thì dùng `Exit Function` thay cho `Exit Sub`.

## Google Apps Script
- Dùng `getValues()` / `setValues()` theo vùng, không `getValue()` từng ô.
- Dùng khóa của `LockService` khi nhiều lần chạy có thể ghi cùng một sheet. Lấy khóa, chờ, và luôn nhả trong `finally`:
  ```javascript
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    // ...
  } finally {
    lock.releaseLock();
  }
  ```
- Gọi `SpreadsheetApp.flush()` khi cần đảm bảo thứ tự ghi.
- Lưu ý giới hạn thời gian chạy của nền tảng; chia lô nếu dữ liệu lớn.

## Office Scripts (Excel trên web, viết bằng TypeScript)
- Không dùng `any`. Dữ liệu từ sheet hoặc người dùng phải được kiểm tra trước khi dùng.
- Không áp toolchain Node (`tsc`, lint, test runner) cho Office Scripts trừ khi dự án đã có đúng lệnh đó. Không mở `typescript.md` để lấy toolchain.
- Đọc/ghi theo vùng với `getValues()` / `setValues()`, hạn chế gọi API cho từng ô.
