# Định dạng manifest và tài liệu wiki

Nguồn sự thật duy nhất của wiki nằm ở `docs/wiki/_meta/manifest.json`. `SUMMARY.md` luôn do `sync_index.py` sinh lại từ file này.

## Schema `_meta/manifest.json`

```json
{
  "schema_version": 1,
  "repo_root": ".",
  "locale": "vi",
  "mode": "lite",
  "baseline_commit": "",
  "repo": { "name": "my-app" },
  "modules": [
    {
      "slug": "core",
      "title": "Core",
      "summary": "Mô hình dữ liệu và logic nghiệp vụ trung tâm; không phụ thuộc CLI hay UI.",
      "sources": ["src/core/"],
      "depends_on": [],
      "status": "done"
    },
    {
      "slug": "cli",
      "title": "CLI",
      "summary": "Điểm vào dòng lệnh, phân tích tham số và gọi tầng core.",
      "sources": ["src/cli.py", "src/commands/*.py"],
      "depends_on": ["core"],
      "status": "planned"
    }
  ],
  "pages": [
    {
      "slug": "data-flow",
      "title": "Luồng xử lý dữ liệu chính",
      "parent": "",
      "goal": "Hiểu dữ liệu đi từ CLI qua core tới lưu trữ.",
      "sources": ["src/cli.py", "src/core/"],
      "status": "planned",
      "ordinal": 0
    }
  ]
}
```

| Trường | Ràng buộc |
| --- | --- |
| `repo_root` | Đường dẫn **tương đối** tới gốc repo (thường `"."`). Đường dẫn tuyệt đối bị báo `ABS_REPO_ROOT`. |
| `locale` | `"vi"` hoặc `"en"` — quyết định nhãn trong `SUMMARY.md`. |
| `mode` | `"lite"` (mặc định) hoặc `"full"`. |
| `baseline_commit` | Commit SHA tại lần xác nhận gần nhất; `""` nếu chưa phải git repo. |
| `modules[].slug`, `pages[].slug` | Kebab-case ASCII (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), duy nhất trong mảng của nó. |
| `modules[].sources`, `pages[].sources` | File, thư mục (`src/core/`) hoặc glob (`src/*.py`) thật trong repo, dùng `/`. |
| `modules[].depends_on` | Danh sách `slug` module mà module này phụ thuộc thật (import/build). |
| `pages[].parent` | `slug` trang cha, hoặc `""` nếu ở gốc. Vị trí file suy ra tự động: `pages/<cha>/<slug>.md`. |
| `status` | `"planned"` \| `"done"` \| `"stale"`. Mục `"planned"` không bắt buộc có file ngay. |
| `ordinal` | Số nguyên sắp thứ tự trang anh em trong `SUMMARY.md`. |

Ở chế độ `lite`, `pages` để `[]` (hoặc bỏ qua).

## Mẫu `ARCHITECTURE.md` (`lite` + `full`)

Giữ ngắn gọn, dễ quét trong 1 lượt đọc (khoảng 50–150 dòng tuỳ quy mô repo). Đường dẫn từ `docs/wiki/ARCHITECTURE.md` lên gốc repo dùng `../../`.

````markdown
# <Tên repo> — Kiến trúc tổng quan

<2–4 câu: repo làm gì, chạy bằng runtime gì, điểm nổi bật hoặc ràng buộc thiết kế chính.>

## Bản đồ module

| Module | Nhiệm vụ | Phụ thuộc | Chi tiết |
| --- | --- | --- | --- |
| Core | Mô hình dữ liệu và logic trung tâm | (không) | [core.md](modules/core.md) |
| CLI | Phân tích lệnh và gọi core | `core` | [cli.md](modules/cli.md) |

## Luồng chính

```mermaid
graph LR
    CLI["CLI (cli.py)"] --> CORE["Core (core/)"]
```

<2–5 dòng tóm tắt luồng thật từ điểm vào đến kết quả, kèm link `#Lx-Ly` tới file nguồn.>

## Điểm vào và lệnh chính

- Điểm vào: [cli.py:1-25](../../src/cli.py#L1-L25)
- Build / test / lint: <suy từ manifest hoặc CI thật, không bịa lệnh.>
````

## Mẫu `modules/<slug>.md` (`lite` + `full`)

Mỗi module đúng **1 file duy nhất, 40–120 dòng** để AI đọc đủ bối cảnh trong 1 lần mở. Đường dẫn từ `docs/wiki/modules/<slug>.md` lên gốc repo dùng `../../../`.

```markdown
# Core

Mô hình dữ liệu và logic nghiệp vụ trung tâm; không phụ thuộc tầng CLI hay I/O ngoài.

## File chính

- [models.py:1-45](../../../src/core/models.py#L1-L45) — định nghĩa kiểu dữ liệu chính.
- [engine.py:10-72](../../../src/core/engine.py#L10-L72) — xử lý nghiệp vụ cốt lõi.

## Ranh giới và luồng

- Nhận input đã validate từ tầng gọi; trả về kiểu kết quả tường minh.
- **Không được gọi ngược** lên `cli/` hoặc đọc trực tiếp biến môi trường.

## Quy ước riêng

- Giữ hàm thuần khi có thể; ném exception cụ thể kèm ngữ cảnh.

## Lệnh đặc thù

- Chỉ cần mục này nếu module có lệnh build/test/migrate riêng; không có thì bỏ hẳn.
```

## Quy tắc cho `pages/` (`full`)

Dành cho người đọc trên GitHub. **Không** áp khung 9 mục cố định, **không** ép sàn số từ hay số sơ đồ Mermaid, **không** cần khối `<cite>` hay `**Section sources**`.

- **Vị trí file** suy từ `parent` (tính `../` theo đúng độ sâu: `pages/a.md` → `../../../`, `pages/a/b.md` → `../../../../`).
- **Tiêu đề:** đúng 1 heading `# <title>` khớp `pages[].title` trong `manifest.json`.
- **Cấu trúc H2:** tự do theo chủ đề thật (ví dụ: *Bối cảnh*, *Luồng dữ liệu*, *Quyết định và đánh đổi*, *Bảng tra cứu*, *Khắc phục sự cố*). Bỏ hẳn mục không có nội dung.
- **Bằng chứng:** mọi nhận định về hành vi code, cấu hình, CLI hoặc luồng gọi phải gắn link tương đối tới file + khoảng dòng thật (`[engine.py:10-35](../../../src/core/engine.py#L10-L35)`).
- **Sơ đồ Mermaid:** chỉ vẽ khi giúp dễ hiểu hơn văn xuôi. Với `locale: "vi"`, viết nhãn có dấu đầy đủ và bọc ngoặc kép `["..."]`, giữ ID nút là ASCII ngắn.
- **Liên kết chéo:** nhắc tới module hoặc trang khác thì gắn link Markdown tương đối (`[Core](../modules/core.md)`). Link tới mục `status: "planned"` chỉ cảnh báo `PENDING_PAGE`.
- **Bảng trước văn xuôi:** thứ liệt kê được (tham số CLI, biến môi trường, mã lỗi, quy tắc) thì đưa vào bảng.
- **Độ dài:** vừa đủ giải thích rõ ràng. Nếu 1 trang phình quá ~3.000–4.000 từ hoặc gộp hơn 2 chủ đề lớn thì tách trang con.
