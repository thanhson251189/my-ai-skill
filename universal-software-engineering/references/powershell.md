# PowerShell

Khác biệt giữa Windows PowerShell 5.1 (`powershell.exe`, có sẵn trên Windows) và PowerShell 7 (`pwsh`) là khác biệt hành vi thật và kéo dài, không phải chuyện phiên bản sẽ tự cũ: script phải chạy trên 5.1 thì không dùng tính năng chỉ có ở 7; không rõ dự án nhắm bản nào thì hỏi một câu.

## Repo tự khai báo ở đâu
Đã có lệnh của dự án (script build, Makefile, CI, Pester config) thì dùng lệnh đó. Chưa có thì chỉ kiểm tra file `.ps1` vừa sửa.

## Bẫy phải biết
- **PowerShell không có formatter mặc định.** Giữ indent theo file gốc, không format lại cả file.
- Kiểm tra cú pháp không cần module, chạy được trên cả 5.1 lẫn 7 (`ParseFile` không ném lỗi khi cú pháp sai — chỉ kết luận fail khi `$e.Count` khác 0; thay `.\script.ps1` bằng file vừa sửa):

```powershell
$t=$null; $e=$null; [System.Management.Automation.Language.Parser]::ParseFile((Resolve-Path -LiteralPath .\script.ps1).ProviderPath,[ref]$t,[ref]$e) | Out-Null; if ($e.Count) { $e | ForEach-Object { $_.Message }; exit 1 }
```

- `PSScriptAnalyzer` không đi kèm PowerShell nên có thể chưa có trên máy. Chỉ dùng khi module đã cài sẵn: `Invoke-ScriptAnalyzer -Path path\to\file.ps1 -Severity Error,Warning` (mặc định nó trả cả mức Information như `PSProvideCommentHelp`, trái quy tắc không comment rườm rà). `Invoke-Formatter` chỉ khi module đã cài và dự án đã có cấu hình. Không tự `Install-Module`; thiếu module thì báo và bỏ qua.
- `$ErrorActionPreference = 'Stop'`: trên 5.1, stderr của lệnh native (git, dotnet, java) bị biến thành lỗi dừng script khi stderr được gộp vào stream PowerShell (vd. `2>&1`, `*>&1`, gán vào biến `$o = ... 2>&1`); PowerShell 7 thì không. Khi gọi lệnh ngoài thì bọc `try/catch` hoặc tạm đặt `Continue` quanh lời gọi.
- Ghi file văn bản/JSON phải chỉ định encoding rõ: trên 5.1 `Set-Content` mặc định ANSI, `Out-File` mặc định UTF-16LE, `-Encoding utf8` trên 5.1 ghi kèm BOM. Cần UTF-8 không BOM thì dùng `[IO.File]::WriteAllText($path, $text, [Text.UTF8Encoding]::new($false))`.

## Lỗi kinh điển
- Script chạy trực tiếp mở đầu bằng `Set-StrictMode -Version 3.0` (giá trị số cố định, chạy được trên cả hai nền tảng; `Latest` đổi hành vi theo bản đang chạy nên không dùng) và `$ErrorActionPreference = 'Stop'`.
- Dùng `"$var"` / `"${var}"` khi nội suy hoặc ghép chuỗi; khi gọi exe thì truyền từng tham số ở biến riêng, không gom cả lệnh vào một chuỗi hay `ArgumentList`.
- Gọi exe ngoài xong thì kiểm tra `$LASTEXITCODE` trước khi coi là thành công.
- Log bằng `Write-Error`, `Write-Warning`, `Write-Output`; `Write-Host` chỉ cho tương tác với người dùng.
- Không dùng `Invoke-Expression`.
- Script nhiều dòng thì không dùng alias khó đọc (`%`, `?`, `gci`...); viết đầy đủ tên lệnh.
- Secret đọc từ biến môi trường hoặc `Get-Credential`; không hardcode.
