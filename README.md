# universal-software-engineering

Quy chuẩn viết code tinh gọn cho agent. Skill nằm trong thư mục `universal-software-engineering`, không nằm ở thư mục gốc repo.

Giấy phép là MIT. `LICENSE` ở gốc repo và trong thư mục skill; bản cài chỉ mang file trong thư mục skill.

## Thiết kế: không khóa phiên bản

Skill cố ý không chứa bảng lệnh hay tên công cụ như một cam kết, vì toolchain đổi liên tục và giữ nó cập nhật là việc không bao giờ xong. File tham chiếu mô tả **cách suy ra lệnh từ chính dự án** (đọc manifest, script, CI), cộng với những bẫy mà nhìn repo không ra (lệnh thoát 0 nhưng chưa chạy test, formatter viết lại cả cây) và các lỗi kinh điển của từng ngôn ngữ. Tên công cụ chỉ đứng ở vị trí ví dụ để nhận diện.

Hệ quả: không cần sửa skill khi một ngôn ngữ ra bản mới hay khi một công cụ hết thời. Cú pháp và API mới thì agent tra tại lúc chạy, theo đúng bản mà dự án nhắm tới. Ngoại lệ có chủ đích: khác biệt hành vi tồn tại lâu giữa PowerShell 5.1 và 7, và khác biệt theo engine SQL — đó là hai chỗ ghi rõ phiên bản/nền tảng vì chúng không tự cũ.

### Quy tắc viết file tham chiếu

Skill nhắm tới việc gần như không phải sửa theo phiên bản ngôn ngữ hay toolchain. Khi thêm hoặc sửa file trong `references/`:

- **Không ghi số phiên bản, tên phát hành, hay cờ chỉ đúng với một bản.** Ngoại lệ: khác biệt hành vi thật và tồn tại lâu giữa hai nền tảng (PowerShell 5.1 vs 7, khác nhau theo engine SQL) — ghi kèm lý do.
- **Không viết bảng lệnh như một cam kết.** Mỗi file đi theo ba mảng: repo tự khai báo ở đâu → bẫy mà repo không tự nói (thoát 0 nhưng chưa kiểm thử, lệnh format lan ra ngoài phạm vi) → lỗi kinh điển của ngôn ngữ.
- **Tên công cụ chỉ đứng ở vị trí ví dụ để nhận diện**, không phải danh sách đầy đủ hay bắt buộc (đọc từ repo trước).
- **Cú pháp/API mới thì tra tại lúc chạy** theo đúng bản mà dự án nhắm (tài liệu chính thức, qua web hoặc công cụ tra cứu tài liệu có sẵn), không chép vào skill. Skill giữ quy tắc và bẫy, không giữ tài liệu tham cứu.
- Code mẫu chỉ dùng cú pháp nền tảng ổn định lâu năm; ví dụ nào có rủi ro theo bản thì kèm câu "theo chuẩn dự án đang đặt".

## Cài cho nhiều agent

Skill dùng chung cho Pi, Claude Code, Codex, OpenCode, Grok, Antigravity và Gemini CLI. Mỗi agent có thư mục user riêng. Cài bản đủ thư mục `universal-software-engineering/` (có `SKILL.md`, `references/`, `LICENSE`), không chỉ chép `SKILL.md`.

| Agent | Thư mục user |
|---|---|
| Pi | `~/.pi/agent/skills/` |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| Grok | `~/.grok/skills/` |
| Antigravity | `~/.gemini/config/skills/` |
| Gemini CLI | `~/.gemini/skills/` |

Antigravity IDE bản cũ còn đọc `~/.gemini/antigravity/skills/`. Codex, Gemini CLI, OpenCode, Antigravity và Pi cũng đọc thư mục dùng chung `~/.agents/skills/`.

Trên Windows, CLI mặc định dùng junction cho Claude Code và Grok (không cần quyền symlink trên NTFS) và tự chép bản copy nếu junction thất bại. Các bản cài không tự theo repo. Sửa skill xong phải cập nhật hoặc cài lại, không chỉ một chỗ.

Grok và OpenCode còn quét `~/.claude/skills`. Bản trong thư mục riêng và bản Claude phải cùng nội dung, lệch nhau thì agent có thể nạp bản cũ.

Đừng thêm `SKILL.md` ở gốc repo: CLI quản lý skill sẽ ngừng tìm thư mục con trừ khi có `--full-depth`.

## Cài đặt

Cần Node.js. Cài global cho các agent đang dùng (không dùng `--all`: nó cài vào mọi agent mà CLI hỗ trợ, hàng chục thư mục thừa):

```bash
npx skills add thanhson251189/my-ai-skill -g -a pi -a claude-code -a codex -a opencode -a grok -a gemini-cli -a antigravity -y
```

Chỉ cài agent đang dùng thì bỏ bớt `-a` tương ứng. Trên Windows không cần thêm `--copy`; CLI tự dùng junction và chép bản copy nếu junction thất bại. Chỉ thêm `--copy` khi muốn bản copy độc lập, vì các bản copy không tự đồng bộ với nhau.

Cập nhật bản mới:

```bash
npx skills update universal-software-engineering -g
```

Lệnh này chỉ tự cập nhật bản cài từ GitHub. Bản cài từ đường dẫn nội bộ (`.` trong `docs/pi.md`) bị bỏ qua với thông báo `Local path`; muốn cập nhật thì chạy lại `npx skills add` với đường dẫn đó.

Kiểm tra bằng `npx skills list -g`, rồi mở lại agent hoặc chạy `/reload`. Máy từng cài 2 kiểu (CLI + copy tay) thì xóa bản copy tay trước, xem `docs/pi.md`.

Với chế độ mặc định (không `--copy`), CLI đặt bản thật ở `~/.agents/skills/`; Claude Code (`~/.claude/skills/`) và Grok (`~/.grok/skills/`) nhận liên kết tới bản thật (symlink trên Linux/macOS, junction trên Windows). Các agent còn lại đọc từ thư mục dùng chung. Với `--copy`, CLI chép bản thật vào thư mục đích: `~/.agents/skills/` cho nhóm dùng chung, `~/.claude/skills/` cho Claude Code và `~/.grok/skills/` cho Grok; các bản copy không tự đồng bộ. Cài xong mở từng agent kiểm tra skill có hiện không; agent nào không thấy thì chép tay thư mục skill vào đường dẫn trong bảng trên.

## Tài liệu theo agent

- Pi: `docs/pi.md`
