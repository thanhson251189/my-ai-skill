# Repo Wiki Builder — 5 script stdlib

Thư mục [`scripts/`](../../../repo-wiki-builder/scripts/common.py) có 1033 dòng Python, không dependency ngoài stdlib. Bốn file CLI chạy độc lập, [`common.py`](../../../repo-wiki-builder/scripts/common.py) là module chia sẻ duy nhất — không script nào import script khác, nên thứ tự chạy không ràng buộc.

## common.py — hằng số và helper đường dẫn

[`common.py`](../../../repo-wiki-builder/scripts/common.py#L13-L15) khai `SLUG_RE`, `ALLOWED_STATUS`, `ALLOWED_MODES` — bộ ba mà validator dùng để phạt metadata. [`common.py`](../../../repo-wiki-builder/scripts/common.py#L20-L26) liệt kê `SKIP_DIRS` (có `.venv`, `node_modules`, `dist`, năm thư mục agent `.qoder`, `.claude`, `.cursor`, `.codex`, `.aider` và **không chặn `bin/`** để giữ điểm vào Dart/Node/Ruby). [`common.py`](../../../repo-wiki-builder/scripts/common.py#L28-L37) giữ `BINARY_EXTENSIONS` — danh sách duy nhất quyết định file nào scanner bỏ qua và validator không dò khoảng dòng.

Hai helper dễ sai nhất vì liên quan Windows:

- [`is_abs_path`](../../../repo-wiki-builder/scripts/common.py#L75-L81) nhận cả `C:\...` lẫn `/...`, bất kể OS đang chạy — nhờ vậy `repo_root` tuyệt đối bị phát hiện trên mọi máy.
- [`link_to_repo_file`](../../../repo-wiki-builder/scripts/common.py#L106-L113) trả về dấu `/` sau khi `os.path.relpath` sinh dấu `\` trên Windows.

[`page_relpath`](../../../repo-wiki-builder/scripts/common.py#L88-L103) dựng đường dẫn trang từ chuỗi `parent` và chặn vòng lặp bằng tập `seen`. [`fenced_lines`](../../../repo-wiki-builder/scripts/common.py#L129-L144) trả tập chỉ số dòng trong khối code để validator khỏi bắt link giả trong ví dụ.

## scan_repo.py — chỉ đọc, chỉ in

[`_iter_repo_files`](../../../repo-wiki-builder/scripts/scan_repo.py#L127-L144) ưu tiên `git ls-files -z --cached --others --exclude-standard` (tôn trọng `.gitignore`, an toàn tên file Unicode/dấu cách, lọc `wiki_rel` và `SKIP_DIRS`), chỉ fallback sang `os.walk` + `_prune_dirs` ([:139-L144](../../../repo-wiki-builder/scripts/scan_repo.py#L139-L144)) khi không phải git repo. [`read_profile`](../../../repo-wiki-builder/scripts/scan_repo.py#L147-L188) duyệt danh sách đó, đếm dòng có trần 4000/file ([`_count_lines`](../../../repo-wiki-builder/scripts/scan_repo.py#L65-L75)) và bỏ file >2 MB hoặc có byte `0x00` ([`_is_binary`](../../../repo-wiki-builder/scripts/scan_repo.py#L55-L62)). Kết quả bị cắt khi serialize: 20 ngôn ngữ, 25 thư mục, 40 manifest/entry/test, 25 file lớn ([:177-L187](../../../repo-wiki-builder/scripts/scan_repo.py#L177-L187)) — scanner không bao giờ trả danh sách vô hạn. [`_git_info`](../../../repo-wiki-builder/scripts/scan_repo.py#L40-L52) ghi thêm `changed_paths` (tối đa 200) nên profile cho biết repo đang dirty ở file nào.

Mặc định script không ghi đĩa; [`main`](../../../repo-wiki-builder/scripts/scan_repo.py#L225-L228) chỉ save JSON khi có `--out`.

## validate_wiki.py — ba lớp kiểm chứng

[`validate`](../../../repo-wiki-builder/scripts/validate_wiki.py#L274-L321) gộp ba họ kiểm tra vào một báo cáo:

- Metadata: [`_check_meta`](../../../repo-wiki-builder/scripts/validate_wiki.py#L61-L77) soi `repo_root` và `mode`; [`_check_items_meta`](../../../repo-wiki-builder/scripts/validate_wiki.py#L79-L108) soi slug, status, `depends_on`, chuỗi `parent`, và sự tồn tại của từng `sources` ([`_check_sources`](../../../repo-wiki-builder/scripts/validate_wiki.py#L51-L58)).
- Từng file `.md`: [`_check_md_file`](../../../repo-wiki-builder/scripts/validate_wiki.py#L135-L164) đòi đúng một heading `#`, dò link chết, link `file://`, và khoảng dòng ngoài phạm vi ([`_check_range`](../../../repo-wiki-builder/scripts/validate_wiki.py#L111-L121)).
- Toàn cục: [`_check_global`](../../../repo-wiki-builder/scripts/validate_wiki.py#L235-L253) bắt file mồ côi và thiếu mục trong `SUMMARY.md`.

**Lớp xoá inline code:** trước khi dò link, mỗi đoạn inline code trên dòng bị thay bằng một dấu `_` tại [`validate_wiki.py`](../../../repo-wiki-builder/scripts/validate_wiki.py#L145), nên nhãn viết kiểu code — ngoặc vuông chứa cặp backtick — vẫn còn ký tự và [`LINK_RE`](../../../repo-wiki-builder/scripts/validate_wiki.py#L26) vẫn khớp. Kiểm chứng bằng một repo giả trong thư mục tạm: link chết có nhãn bọc backtick bị báo `BROKEN_LINK`, tức nhãn không làm link vô hình nữa. Chiều ngược thì chưa ổn: nếu **đường dẫn** cũng bọc backtick, phần tử trong ngoặc tròn hoá thành `_` và validator báo `BROKEN_LINK '_'`. [`formats.md`](../../../repo-wiki-builder/references/formats.md#L104-L105) chỉ dùng nhãn trần, còn wiki của repo này bọc backtick gần như mọi dòng — cả hai kiểu đều đi qua được `L145`. Dòng nằm trong code fence bị bỏ qua hẳn ([:143](../../../repo-wiki-builder/scripts/validate_wiki.py#L143), tập chỉ số từ [`fenced_lines`](../../../repo-wiki-builder/scripts/common.py#L129-L144)), nên link chết giấu trong khối code không script nào của skill dò.

Cờ [`--only`](../../../repo-wiki-builder/scripts/validate_wiki.py#L292-L293) bỏ luôn lớp metadata lẫn toàn cục — hữu ích khi vừa viết một trang, nhưng không chứng minh wiki nhất quán. [`--fix`](../../../repo-wiki-builder/scripts/validate_wiki.py#L180-L209) chỉ sửa link chết khớp **duy nhất một** file trong `git ls-files`; mơ hồ thì ghi `FIX_SKIP` và để nguyên. Exit code: [`_print_report`](../../../repo-wiki-builder/scripts/validate_wiki.py#L271) trả 1 khi có lỗi (hoặc có cảnh báo nếu `--strict`), [`main`](../../../repo-wiki-builder/scripts/validate_wiki.py#L337-L339) trả 2 khi thiếu thư mục wiki và [`validate`](../../../repo-wiki-builder/scripts/validate_wiki.py#L277-L279) trả 2 khi manifest đọc không được.

## sync_index.py — sinh SUMMARY

[`build_summary`](../../../repo-wiki-builder/scripts/sync_index.py#L78-L105) dựng cây module rồi tới trang lồng qua [`_render_pages`](../../../repo-wiki-builder/scripts/sync_index.py#L58-L75) (`walk` đệ quy, sắp theo `ordinal` rồi `slug` ở [:49](../../../repo-wiki-builder/scripts/sync_index.py#L49)). Nhãn Việt/Anh chọn bởi [`_labels_for`](../../../repo-wiki-builder/scripts/sync_index.py#L35-L36). Trang `planned` hiện hậu tố `— _planned_` ([`_status_tag`](../../../repo-wiki-builder/scripts/sync_index.py#L39-L41)).

## diff_stale.py — wiki lạc code

Mặc định script so `baseline_commit` với `git diff --name-status baseline..HEAD` ([`_collect_diff`](../../../repo-wiki-builder/scripts/diff_stale.py#L76-L95)) rồi map đường dẫn thay đổi vào `sources` qua [`matches_scope`](../../../repo-wiki-builder/scripts/common.py#L116-L126) — chính xác trước, sau đó prefix thư mục, cuối cùng glob ([:52](../../../repo-wiki-builder/scripts/diff_stale.py#L52)). Rename được xử lý cả đường cũ lẫn đường mới, và đường cũ bị đánh dấu đã xoá ([`_parse_name_status`](../../../repo-wiki-builder/scripts/diff_stale.py#L16-L42), in ra ở [:72](../../../repo-wiki-builder/scripts/diff_stale.py#L72)).

Cờ `--working` đổi hai thứ: phạm vi diff bỏ `..HEAD` để lấy đúng `git diff baseline` — tức toàn bộ thay đổi chưa commit ([:79](../../../repo-wiki-builder/scripts/diff_stale.py#L79)) — và cộng thêm file untracked từ `git ls-files --others --exclude-standard` ([:85](../../../repo-wiki-builder/scripts/diff_stale.py#L85)). Không có cờ này thì script chỉ in cảnh báo "working tree còn thay đổi" ([:106-L107](../../../repo-wiki-builder/scripts/diff_stale.py#L106-L107)) nên **bỏ sót đúng phần dễ làm wiki lạc nhất**. [`_is_ignored`](../../../repo-wiki-builder/scripts/diff_stale.py#L60-L63) loại thư mục wiki và `SKIP_DIRS` khỏi danh sách "chưa node nào phủ". [`_set_baseline`](../../../repo-wiki-builder/scripts/diff_stale.py#L118-L127) (gọi sớm trong `main` ở [:147-L148](../../../repo-wiki-builder/scripts/diff_stale.py#L147-L148)) ghi `git rev-parse HEAD` vào `baseline_commit` rồi thoát; lỗi git trả exit 2. `--apply` chỉ hạ `done` xuống `stale`, giữ nguyên `baseline_commit`, không xoá trang ([:168-L176](../../../repo-wiki-builder/scripts/diff_stale.py#L168-L176)). Muốn thử trên một mốc khác thì `--since` đè `baseline_commit`, và manifest thiếu baseline là script dừng với exit 2 ([:150-L153](../../../repo-wiki-builder/scripts/diff_stale.py#L150-L153)).

## Chạm đĩa

Năm chỗ chạm đĩa, đều phải xin bằng cờ (trừ `sync_index.py`): `scan_repo.py --out` ([:227](../../../repo-wiki-builder/scripts/scan_repo.py#L227)), `sync_index.py` ghi `SUMMARY.md` ([:124](../../../repo-wiki-builder/scripts/sync_index.py#L124)), `validate_wiki.py --fix` ghi lại trang ([:208](../../../repo-wiki-builder/scripts/validate_wiki.py#L208)), `diff_stale.py --set-baseline` ([:125](../../../repo-wiki-builder/scripts/diff_stale.py#L125)) và `diff_stale.py --apply` ghi manifest ([:175](../../../repo-wiki-builder/scripts/diff_stale.py#L175)). Ba chỗ ghi JSON đi qua [`save_json`](../../../repo-wiki-builder/scripts/common.py#L59-L61) — hàm duy nhất tạo thư mục cha; hai chỗ còn lại gọi `write_text` trực tiếp. [`force_utf8`](../../../repo-wiki-builder/scripts/common.py#L40-L44) ép cả stdout lẫn stderr sang UTF-8 để console Windows không vỡ tiếng Việt.
