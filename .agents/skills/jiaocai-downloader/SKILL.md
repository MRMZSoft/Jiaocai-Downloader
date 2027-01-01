---
name: jiaocai-downloader
description: >-
  Development, SmartEdu parsing, UI guardrails, PyInstaller Windows packaging,
  and concise docs/release SOP for MRMZSoft/Jiaocai-Downloader. Use when fixing
  resource parsing or download bugs, editing Jiaocai-Downloader.py or
  jiaocai_core.py, updating README.md, packaging Jiaocai-Downloader.exe /
  release zip archives, or drafting GitHub Release notes.
---

# Jiaocai-Downloader Development & Release SOP

## 1. Sync & Load Only What You Need

1. Run `git fetch origin --prune` and check recent commits + open Issues before changing code.
2. Read the reference matching your task:
   - SmartEdu routes, security headers, download integrity, or Tkinter UI/threading rules: read [architecture-and-parsing.md](./references/architecture-and-parsing.md).
   - PyInstaller packaging, Windows `.zip` contents, README trimming, or GitHub Release notes: read [release-and-docs.md](./references/release-and-docs.md).

## 2. Core & UI Guardrails

- Keep `jiaocai_core.py` free of GUI imports; keep user-facing error messages as `ResourceError` in concise Chinese.
- When debugging a failing resource ID / Issue:
  1. Inspect the actual SmartEdu detail JSON (status, `ti_items`, `relations`, `ti_storage`, `ti_format`) before touching route rules.
  2. Never weaken `platform_host()`, HTTPS downgrade checks, `%PDF-` / size / MD5 checks, or Windows reserved-name sanitization (`CON`, `NUL`, `COM1-9`, `LPT1-9`) as a workaround.
- When editing `Jiaocai-Downloader.py`:
  1. Keep the classic `450x200` `cosmo` layout and 18px `Progressbar` compensation untouched unless redesign is requested.
  2. Never call `messagebox`, `filedialog`, or widget `.config()` from worker threads; push events to `self.events`.
  3. Preserve single-PDF `asksaveasfilename` vs multi-PDF `askdirectory` + non-overwriting `(2)` numbering in `prepare_tasks()`.

## 3. Packaging & Writing Rules (Anti-AI-Fluff)

Read [release-and-docs.md](./references/release-and-docs.md) before editing `README.md`, building `.exe`, or publishing a Release.

| Do NOT write / do | Do instead |
| --- | --- |
| Empty openers ("本次更新全面升级……") | Start directly with `## 更新` / `## 新增` / `## 修复` |
| Patronizing basics ("解压后双击 exe 运行", "复制链接粘贴到输入框") | Delete obvious UI tutorials; keep only non-obvious behavior (e.g. multi-PDF folder mode, `.part` cleanup) |
| Full repo directory tree in `README.md` | Omit; GitHub already renders the file tree |
| Bare `.exe` inside release `.zip` | Always bundle `Jiaocai-Downloader.exe` + `LICENSE` + `THIRD_PARTY_NOTICES.md` |
| Hardcoded version numbers in README (`v2.0.0`) | Link to `releases/latest` and use dynamic GitHub badges |
| Delete disclaimer or upstream MIT credit | Always keep `免责声明` and `tchMaterial-parser v4.4` attribution |

## 4. Mandatory Verification

1. Run the zero-dependency project checker (syntax, core/UI isolation, UI lock, attribution, headless unit tests, git hygiene):
   ```powershell
   python .agents/skills/jiaocai-downloader/scripts/check_repo.py
   ```
2. If you added a new route, parser edge case, or filename rule, add a matching assertion to [check_repo.py](./scripts/check_repo.py) (mocked/offline — no live network dependency).
3. If you packaged a release archive, also verify the zip contract and get SHA-256:
   ```powershell
   python .agents/skills/jiaocai-downloader/scripts/check_repo.py --zip dist/Jiaocai-Downloader_vX.Y.Z_x64.zip
   ```
4. If `Jiaocai-Downloader.py` changed, launch `python Jiaocai-Downloader.py` locally to confirm the `450x200` window, `icon.ico`, and menu bar render cleanly without layout clipping.
