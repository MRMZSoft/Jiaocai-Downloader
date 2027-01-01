# Jiaocai-Downloader Workspace Rules

Repository: `MRMZSoft/Jiaocai-Downloader` (Windows desktop PDF downloader for SmartEdu, Python `3.10+`, MIT License).

## Collaboration & Git Hygiene

- Run `git fetch origin --prune` and check recent commits + open Issues/PRs before non-trivial edits.
- Never commit `dist/`, `build/`, `.venv/`, `.idea/`, `*.exe`, `*.zip`, `*.part`, or local secrets.
- Keep the entrypoint filename spelled exactly `Jiaocai-Downloader.py` (never rename back to legacy typos).

## Architecture Invariants (Do Not Break)

- **Strict core/UI separation**: `jiaocai_core.py` MUST NOT import `tkinter` or `ttkbootstrap`; keep it headless and unit-testable with stdlib + `requests` only.
- **Tkinter main-thread rule**: Worker threads (`resolve_page`, `run_downloads`, `run_download`) may ONLY push tuples to `self.events` (`queue.Queue`). All widget updates, `messagebox`, and `filedialog` calls MUST run on the main thread inside `process_events()`.
- **Locked classic UI**: Preserve `Style(theme="cosmo")`, `("System", 20)`, `450x200` non-resizable window, 18px `progress_bar` height compensation, and `_MEIPASS` lookup for `icon.ico` unless the user explicitly asks to redesign the UI.
- **Network & download safety**:
  - Send SmartEdu headers (`Authorization`, `X-ND-AUTH`, `Origin`, `Referer`) ONLY when `platform_host(host)` matches `ykt.cbern.com.cn` or `smartedu.cn`.
  - Keep `allow_redirects=False` manual redirect validation (blocking HTTPS -> HTTP downgrade) and strict `^[\w-]+$` validation on `resource_id` / `kind`.
  - Keep atomic `.jiaocai-*.part` download -> `%PDF-` / size / MD5 verification -> `os.replace()` -> `finally` temp cleanup.
- **Legal & upstream attribution**: Preserve `LICENSE` (MIT), `THIRD_PARTY_NOTICES.md` (`tchMaterial-parser v4.4`, MIT), the `关于我们` attribution link, and the `README.md` disclaimer (`免责声明`).

## Output & Documentation Style

- Write concise, direct Chinese for `README.md`, PRs, and GitHub Releases; skip empty openers, basic unpack/double-click instructions, and redundant directory trees.
- Use dynamic GitHub badges (`shields.io/github/...`) instead of hardcoded version numbers in README prose/badges.
- Never claim support for login-only or image-only resources unless actually implemented and verified.

## Verification Bar (Required Before Pushing)

Run and pass the deterministic check script with 0 failures:

```powershell
python .agents/skills/jiaocai-downloader/scripts/check_repo.py
```

For parsing, UI, packaging, README, or GitHub Release work, activate the `jiaocai-downloader` skill.
