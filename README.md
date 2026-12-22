# my-ai-skill

Bộ hai skill cho agent trong repo này:

- `universal-software-engineering/` — quy chuẩn viết code tinh gọn đa ngôn ngữ.
- `repo-wiki-builder/` — sinh bản đồ kiến trúc và wiki tinh gọn 2 tầng (`lite` mặc định cho AI, `full` mở rộng cho người đọc) vào `docs/wiki/`; cần Python 3.9+ (thuần stdlib), chi tiết trong `repo-wiki-builder/SKILL.md`.

Mỗi skill nằm trong thư mục riêng; không đặt `SKILL.md` ở gốc repo (CLI quản lý skill sẽ ngừng tìm thư mục con trừ khi có `--full-depth`).

Giấy phép là MIT. `LICENSE` ở gốc repo và trong từng thư mục skill; bản cài chỉ mang file trong thư mục skill.

## Thiết kế: không khóa phiên bản (`universal-software-engineering`)

Quy tắc này áp dụng cho `universal-software-engineering/` (riêng `repo-wiki-builder/` có kèm các script Python 3.9+ thuần stdlib trong `scripts/` để quét repo, sinh `SUMMARY.md`, kiểm chứng link/dòng nguồn thật và phát hiện mục `stale`).

Skill cố ý không chứa bảng lệnh hay tên công cụ như một cam kết, vì toolchain đổi liên tục và giữ nó cập nhật là việc không bao giờ xong. File tham chiếu mô tả **cách suy ra lệnh từ chính dự án** (đọc manifest, script, CI), cộng với những bẫy mà nhìn repo không ra (lệnh thoát 0 nhưng chưa chạy test, formatter viết lại cả cây) và các lỗi kinh điển của từng ngôn ngữ. Tên công cụ chỉ đứng ở vị trí ví dụ để nhận diện.

Hệ quả: không cần sửa skill khi một ngôn ngữ ra bản mới hay khi một công cụ hết thời. Cú pháp và API mới thì agent tra tại lúc chạy, theo đúng bản mà dự án nhắm tới. Ngoại lệ có chủ đích: khác biệt hành vi tồn tại lâu giữa PowerShell 5.1 và 7, và khác biệt theo engine SQL — đó là hai chỗ ghi rõ phiên bản/nền tảng vì chúng không tự cũ.

### Quy tắc viết file tham chiếu

Skill nhắm tới việc gần như không phải sửa theo phiên bản ngôn ngữ hay toolchain. Khi thêm hoặc sửa file trong `references/`:

- **Không ghi số phiên bản, tên phát hành, hay cờ chỉ đúng với một bản.** Ngoại lệ: khác biệt hành vi thật và tồn tại lâu giữa hai nền tảng (PowerShell 5.1 vs 7, khác nhau theo engine SQL) — ghi kèm lý do.
- **Không viết bảng lệnh như một cam kết.** Mỗi file đi theo ba mảng: repo tự khai báo ở đâu → bẫy mà repo không tự nói (thoát 0 nhưng chưa kiểm thử, lệnh format lan ra ngoài phạm vi) → lỗi kinh điển của ngôn ngữ.
- **Tên công cụ chỉ đứng ở vị trí ví dụ để nhận diện**, không phải danh sách đầy đủ hay bắt buộc (đọc từ repo trước).
- **Cú pháp/API mới thì tra tại lúc chạy** theo đúng bản mà dự án nhắm (tài liệu chính thức, qua web hoặc công cụ tra cứu tài liệu có sẵn), không chép vào skill. Skill giữ quy tắc và bẫy, không giữ tài liệu tham cứu.
- Code mẫu chỉ dùng cú pháp nền tảng ổn định lâu năm; ví dụ nào có rủi ro theo bản thì kèm câu "theo chuẩn dự án đang đặt".

## Cài đặt

Cần Node.js. Cài global cho các agent đang dùng (không dùng `--all`: nó cài vào mọi agent mà CLI hỗ trợ, hàng chục thư mục thừa):

```bash
npx skills add thanhson251189/my-ai-skill -g -a pi -a claude-code -a codex -a opencode -a grok -a gemini-cli -a antigravity -y
```

Chỉ cài agent đang dùng thì bỏ bớt `-a` tương ứng. Lệnh trên cài mọi skill trong repo (cả `repo-wiki-builder`). Trên Windows không cần thêm `--copy`; CLI tự dùng junction và chép bản copy nếu junction thất bại. Chỉ thêm `--copy` khi muốn bản copy độc lập, vì các bản copy không tự đồng bộ với nhau.

Cập nhật bản mới:

```bash
npx skills update universal-software-engineering -g
```

Với `repo-wiki-builder`, dùng cùng lệnh với tên skill tương ứng (`npx skills update repo-wiki-builder -g`).

Lệnh này chỉ tự cập nhật bản cài từ GitHub. Bản cài từ đường dẫn nội bộ (như `.`) bị bỏ qua với thông báo `Local path`; muốn cập nhật thì chạy lại `npx skills add` với đường dẫn đó.

Kiểm tra bằng `npx skills list -g`, rồi mở lại agent hoặc chạy `/reload`. Máy từng cài 2 kiểu (CLI + copy tay) thì xóa bản copy tay trước để tránh che bản CLI.

Với chế độ mặc định (không `--copy`), CLI đặt bản thật ở `~/.agents/skills/`; Claude Code (`~/.claude/skills/`) và Grok (`~/.grok/skills/`) nhận liên kết tới bản thật (symlink trên Linux/macOS, junction trên Windows). Các agent còn lại đọc từ thư mục dùng chung. Với `--copy`, CLI chép bản thật vào thư mục đích: `~/.agents/skills/` cho nhóm dùng chung, `~/.claude/skills/` cho Claude Code và `~/.grok/skills/` cho Grok; các bản copy không tự đồng bộ. Cài xong mở từng agent kiểm tra skill có hiện không; agent nào không thấy thì chép tay nguyên thư mục skill (gồm cả `references/`, `LICENSE` và `scripts/` nếu có) vào thư mục `skills/` của agent đó.

## Cách dùng `universal-software-engineering`

Không cần runtime hay cấu hình phụ. Agent tự nạp skill khi viết, sửa, refactor, review, debug hoặc thiết lập dự án; agent hỗ trợ gọi tay (như Pi) có thể dùng `/skill:universal-software-engineering`.

### Mẫu cấu hình `AGENTS.md` / `CLAUDE.md`

Dán đoạn sau vào `AGENTS.md` (hoặc `CLAUDE.md`) của dự án hoặc file global rules để agent luôn tuân thủ thay vì phụ thuộc tự nhận diện:

```markdown
## Quy chuẩn code
- Luôn nạp và tuân thủ skill `universal-software-engineering` khi viết, sửa, refactor, review, debug hoặc thiết lập dự án; không bỏ qua bước chạy kiểm tra và tóm tắt thay đổi.
```

*(Dùng cả hai skill thì gộp khối này với khối `## Bản đồ mã nguồn` bên dưới vào cùng một file.)*

## Cách dùng `repo-wiki-builder`

Gọi trực tiếp trong repo đích (agent hỗ trợ gọi tay như Pi có thể thêm `/skill:repo-wiki-builder` ở đầu câu):

- **Bản `lite` (mặc định, cho AI đọc nhanh):** *"Dùng skill repo-wiki-builder lập bản đồ repo cho dự án này."*
- **Bản `full` (cho người đọc, duyệt cây trước khi viết):** *"Dùng skill repo-wiki-builder mở rộng docs/wiki/ sang chế độ full, cho tôi duyệt cây trang trước khi viết."*
- **Cập nhật tăng dần (`incremental`, dựa trên `git diff`):** *"Dùng skill repo-wiki-builder cập nhật tăng dần docs/wiki/."*

### Mẫu cấu hình `AGENTS.md` / `CLAUDE.md`

Dán đoạn sau vào `AGENTS.md` (hoặc `CLAUDE.md`) ở gốc dự án hoặc file cấu hình global tùy nhu cầu:

```markdown
## Bản đồ mã nguồn
- Nếu repo chưa có `docs/wiki/` (bỏ qua thư mục chỉ vài file đơn lẻ hoặc câu hỏi khái niệm không đụng repo), hỏi xác nhận một câu trước khi chạy skill `repo-wiki-builder` chế độ `lite` lần đầu.
- Nếu repo đã có `docs/wiki/`, đọc `docs/wiki/ARCHITECTURE.md` và `docs/wiki/SUMMARY.md` trước khi grep toàn repo; khi làm việc trong một module cụ thể, đọc trước `docs/wiki/modules/<slug>.md`.
- Không tự cập nhật wiki sau các sửa nhỏ lẻ; trước khi commit thay đổi đáng kể, tự chạy skill `repo-wiki-builder` chế độ `incremental` (`diff_stale.py --working --apply`) để cập nhật các mục bị ảnh hưởng trong `docs/wiki/`.
```

*(Muốn agent tự chạy `lite` ngay không cần hỏi thì đổi "hỏi xác nhận một câu trước khi chạy" thành "tự chạy".)*

### Xử lý git cho `docs/wiki/`

- **Repo cá nhân / team dùng chung:** commit `docs/wiki/` để chia sẻ và đồng bộ nhiều máy.
- **Repo không muốn thêm thư mục lạ:** thêm `docs/wiki/` vào `.git/info/exclude` (chỉ bỏ qua trên máy cục bộ, không sửa `.gitignore` chung).
