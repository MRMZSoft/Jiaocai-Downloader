# Jiaocai-Downloader Packaging, Release & Docs Reference

## PyInstaller Build (Windows x64)

Build inside a clean `.venv` (Python `3.10+`) with `requirements.txt` and `pyinstaller` installed:

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name Jiaocai-Downloader --icon icon.ico --add-data "icon.ico;." --collect-data ttkbootstrap Jiaocai-Downloader.py
```

Output binary: `dist/Jiaocai-Downloader.exe`.

## Release Archive Contract

- Filename: `Jiaocai-Downloader_vX.Y.Z_x64.zip`
- Required files at the zip root (no nested junk folders, no `.part` / `__pycache__`):
  1. `Jiaocai-Downloader.exe`
  2. `LICENSE`
  3. `THIRD_PARTY_NOTICES.md`
- Package & verify:
  ```powershell
  Compress-Archive -Path dist/Jiaocai-Downloader.exe, LICENSE, THIRD_PARTY_NOTICES.md -DestinationPath dist/Jiaocai-Downloader_vX.Y.Z_x64.zip -Force
  python .agents/skills/jiaocai-downloader/scripts/check_repo.py --zip dist/Jiaocai-Downloader_vX.Y.Z_x64.zip
  ```

## GitHub Release Template

- Tag & Title: `vX.Y.Z`
- Body:

```markdown
## 新增

- **模块名**：一句话说明新增能力

## 改进与修复

- **模块名**：一句话说明改动或修复

## 校验和

| 文件 | 大小 | SHA-256 |
| --- | --- | --- |
| [Jiaocai-Downloader_vX.Y.Z_x64.zip](https://github.com/MRMZSoft/Jiaocai-Downloader/releases/download/vX.Y.Z/Jiaocai-Downloader_vX.Y.Z_x64.zip) | XX.XX MB | `<64-char-sha256>` |

**Full Changelog**: https://github.com/MRMZSoft/Jiaocai-Downloader/compare/vPREV...vX.Y.Z
```

## README Guardrails

- Header: centered title + 1-line description + dynamic shields (`release`, `license`, `Python 3.10+`, `Windows`) + `demo.png`.
- Features: short, scannable bullets (max 1 line each); no marketing filler.
- Usage / Install: direct `Releases` download link (no "unzip and double-click" hand-holding), source run commands, optional PyInstaller command, and non-obvious notes only (`.part` atomic save, multi-PDF folder mode, `STOP` behavior).
- Must retain:
  - Upstream credit to `tchMaterial-parser v4.4` + [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
  - Legal `免责声明` (non-official tool, no hosting, copyright stays with rightsholders)
  - `MIT License` link
