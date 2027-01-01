# Jiaocai-Downloader Architecture & SmartEdu Parsing Reference

## File Responsibilities

| File | Role | Hard Constraint |
| --- | --- | --- |
| `jiaocai_core.py` | URL routing, SmartEdu JSON resolution, multi-mirror download, integrity checks, filename sanitization | Zero `tkinter` / `ttkbootstrap` imports; stdlib + `requests` only |
| `Jiaocai-Downloader.py` | `DownloaderApp` UI, `queue.Queue` event pump, `ThreadPoolExecutor(max_workers=3)`, `prepare_tasks()` | Main thread owns all Tk widgets & dialogs |
| `requirements.txt` | Runtime deps (`requests>=2.32.3,<3`, `ttkbootstrap>=2.2.7,<3`) | Keep minimal; do not add PyInstaller or dev-only tools here |
| `THIRD_PARTY_NOTICES.md` | Upstream `tchMaterial-parser v4.4` MIT license text (`14c4e4565ee4327eef303eb4e782316dc94f83d9`) | Must stay in repo root and inside every release `.zip` |

## SmartEdu URL Routing (`page_details_url`)

`DATA_ROOT = "https://s-file-1.ykt.cbern.com.cn/zxx"`

1. Host must satisfy `platform_host(host)`: exact or subdomain of `ykt.cbern.com.cn` or `smartedu.cn`.
2. `resource_id` and `kind` MUST match `^[\w-]+$` (blocks path traversal / injected query paths).
3. Route table:
   - `/tchMaterial/detail` (`assets_document`) -> `ndrv2/resources/tch_material/details/{id}.json`
   - `/qualityCourse` (`courseId` -> `quality_course`) -> `ndrv2/resources/{id}.json`
   - `/syncClassroom/classActivity` (`activityId` -> `national_lesson`), `/syncClassroom/prepare/detail` (`resourceId` -> `prepare_sub_type`), `/syncClassroom/detail` (`resourceId`, `resourceType`) -> `ndrv2/{kind}/resources/details/{id}.json`
   - Fallback / `thematic_course` -> `ndrs/special_edu/resources/details/{id}.json` (`thematic_course` additionally fetches `ndrs/special_edu/thematic_course/{id}/resources/list.json`)

## Mirror Resolution & File Selection

- `storage_urls(item)` rewrites `cs_path:${ref-path}` -> `https://r1-ndr-private.ykt.cbern.com.cn` and expands `r1`/`r2`/`r3` mirror hosts for `r[123]-ndr(?:-private)?\.ykt\.cbern\.com\.cn`.
- `select_item(items)` filters PDF items with non-empty URLs and prioritizes `ti_is_source_file` or `ti_file_flag == "source"`.
- `resolve()` rejects/warns on `OFFLINE` / `DELETED` / `REMOVED` records, traverses `relations` recursively, and deduplicates by `resource.urls[0]`.
- Known upstream caveat (e.g. Issue #1): some platform IDs only publish preview slide JPEGs (`custom_properties.preview`) without downloadable PDF `ti_items`, or return 401/403 on private buckets. Surface a clear `ResourceError` rather than saving corrupt files.

## Security & Integrity Pipeline (`SmartEduClient`)

- `request_headers(url)` attaches `Authorization: Bearer 0`, `X-ND-AUTH: MAC id="0",nonce="0",mac="0"`, `Origin`, and `Referer` ONLY for `platform_host()`. Always sends `Accept-Encoding: identity` so `Content-Length` matches written bytes.
- `get()` uses `allow_redirects=False` (max 6 hops), validates `Location`, blocks HTTPS -> HTTP downgrade, and recomputes headers per hop.
- `download()` streams to `.jiaocai-*.part` in `destination.parent`:
  1. Reject HTTP `!= 200` and error `Content-Type` (`text/html`, `xml`, `json`).
  2. Reject empty bodies, HTML/XML/JSON error prefixes, and missing `%PDF-` magic header in first 1024 bytes.
  3. Verify `Content-Length` (when uncompressed), `ti_md5` (when 32-hex), and fallback `resource.size`.
  4. Commit via `os.replace(temporary, destination)`; `finally` unlinks leftover `.part`.

## Classic UI & Threading Contract (`Jiaocai-Downloader.py`)

- Window: `Style(theme="cosmo")`, font `("System", 20)`, `TButton` `padding=4`, `450x200`, `resizable(False, False)`.
- Progress bar: `length=400`, `ipady=max(0, (18 - self.progress_bar.winfo_reqheight()) // 2)`.
- Icon: resolve `icon.ico` relative to `getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)`.
- Event pump: `process_events()` drains up to 300 events every 80ms; handles `resolved`, `progress`, `state`, `finished`, and clean shutdown (`self.closing`).
- Filenames: `safe_filename()` strips illegal Windows/control chars, prefixes `_` for reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1-9`, `LPT1-9`), caps stem at 110 chars. `prepare_tasks()` avoids collisions case-insensitively with ` (2)` suffixes.
