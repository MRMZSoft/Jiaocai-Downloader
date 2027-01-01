#!/usr/bin/env python3
"""Deterministic guard & headless self-test script for MRMZSoft/Jiaocai-Downloader.

Usage:
    python .agents/skills/jiaocai-downloader/scripts/check_repo.py
    python .agents/skills/jiaocai-downloader/scripts/check_repo.py --zip dist/Jiaocai-Downloader_v2.0.0_x64.zip
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import py_compile
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
FAILURES: list[str] = []
WARNINGS: list[str] = []


def ok(msg: str) -> None:
    print(f"[PASS] {msg}")


def fail(msg: str) -> None:
    FAILURES.append(msg)
    print(f"[FAIL] {msg}", file=sys.stderr)


def warn(msg: str) -> None:
    WARNINGS.append(msg)
    print(f"[WARN] {msg}", file=sys.stderr)


def check_python_and_syntax() -> None:
    if sys.version_info < (3, 10):
        fail(f"Python 3.10+ required, got {sys.version.split()[0]}")
    else:
        ok(f"Python version = {sys.version.split()[0]}")

    for name in ("jiaocai_core.py", "Jiaocai-Downloader.py"):
        target = REPO_ROOT / name
        if not target.exists():
            fail(f"Missing required source file: {name}")
            continue
        try:
            py_compile.compile(str(target), doraise=True)
            ok(f"Syntax compile passed: {name}")
        except py_compile.PyCompileError as exc:
            fail(f"Syntax error in {name}: {exc}")


def check_core_ui_isolation_and_ui_locks() -> None:
    core_path = REPO_ROOT / "jiaocai_core.py"
    ui_path = REPO_ROOT / "Jiaocai-Downloader.py"

    tree = ast.parse(core_path.read_text(encoding="utf-8"), filename=str(core_path))
    forbidden = {"tkinter", "ttkbootstrap"}
    found_gui_imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in forbidden:
                    found_gui_imports.add(root_pkg)
        elif isinstance(node, ast.ImportFrom) and node.module:
            root_pkg = node.module.split(".")[0]
            if root_pkg in forbidden:
                found_gui_imports.add(root_pkg)

    if found_gui_imports:
        fail(f"jiaocai_core.py must stay headless, found GUI imports: {sorted(found_gui_imports)}")
    else:
        ok("jiaocai_core.py has zero tkinter/ttkbootstrap imports")

    ui_src = ui_path.read_text(encoding="utf-8")
    required_ui_markers = [
        ('Style(theme="cosmo")', 'cosmo theme lock'),
        ('geometry("450x200")', '450x200 classic geometry lock'),
        ('resizable(False, False)', 'non-resizable window lock'),
        ('_MEIPASS', 'PyInstaller _MEIPASS icon lookup'),
        ('queue.Queue()', 'thread-safe UI event queue'),
        ('tchMaterial-parser', 'About dialog upstream attribution'),
    ]
    for marker, label in required_ui_markers:
        if marker in ui_src:
            ok(f"UI guardrail present: {label}")
        else:
            fail(f"Missing UI guardrail in Jiaocai-Downloader.py: {label} ({marker})")


def check_legal_and_docs() -> None:
    lic = REPO_ROOT / "LICENSE"
    notices = REPO_ROOT / "THIRD_PARTY_NOTICES.md"
    readme = REPO_ROOT / "README.md"

    if lic.exists() and "MIT License" in lic.read_text(encoding="utf-8"):
        ok("LICENSE present (MIT)")
    else:
        fail("LICENSE missing or not MIT License")

    if notices.exists():
        text = notices.read_text(encoding="utf-8")
        if "tchMaterial-parser" in text and "MIT License" in text:
            ok("THIRD_PARTY_NOTICES.md retains upstream MIT attribution")
        else:
            fail("THIRD_PARTY_NOTICES.md missing tchMaterial-parser / MIT text")
    else:
        fail("Missing THIRD_PARTY_NOTICES.md")

    if readme.exists():
        rtext = readme.read_text(encoding="utf-8")
        if "免责声明" in rtext and "THIRD_PARTY_NOTICES.md" in rtext:
            ok("README.md retains disclaimer and THIRD_PARTY_NOTICES.md reference")
        else:
            fail("README.md is missing 免责声明 or THIRD_PARTY_NOTICES.md reference")
    else:
        fail("Missing README.md")


def check_core_contracts() -> None:
    sys.path.insert(0, str(REPO_ROOT))
    try:
        import jiaocai_core as core
    except ModuleNotFoundError as exc:
        fail(f"Cannot import jiaocai_core ({exc}); run inside the project venv with requirements.txt installed")
        return

    try:
        # 1. Host whitelist & auth header isolation
        assert core.platform_host("basic.smartedu.cn") is True
        assert core.platform_host("r1-ndr.ykt.cbern.com.cn") is True
        assert core.platform_host("evil-smartedu.cn") is False
        assert core.platform_host("smartedu.cn.evil.com") is False

        pub_headers = core.request_headers("https://example.com/file.pdf")
        assert "Authorization" not in pub_headers and "X-ND-AUTH" not in pub_headers
        edu_headers = core.request_headers("https://r1-ndr-private.ykt.cbern.com.cn/a.pdf")
        assert edu_headers.get("Authorization") == "Bearer 0"
        assert edu_headers.get("Accept-Encoding") == "identity"
        ok("Host whitelist & header isolation verified")

        # 2. URL routing & validation
        url, rid, kind = core.page_details_url(
            "https://basic.smartedu.cn/tchMaterial/detail?contentType=assets_document&contentId=abc-123"
        )
        assert url.endswith("/ndrv2/resources/tch_material/details/abc-123.json")
        assert rid == "abc-123" and kind == "assets_document"

        url2, rid2, kind2 = core.page_details_url(
            "https://basic.smartedu.cn/syncClassroom/classActivity?activityId=act_42"
        )
        assert url2.endswith("/ndrv2/national_lesson/resources/details/act_42.json")
        assert rid2 == "act_42" and kind2 == "national_lesson"

        url3, rid3, kind3 = core.page_details_url(
            "https://basic.smartedu.cn/qualityCourse?courseId=course-9"
        )
        assert url3.endswith("/ndrv2/resources/course-9.json")
        assert rid3 == "course-9" and kind3 == "quality_course"

        for bad_url in (
            "https://example.com/tchMaterial/detail?contentId=abc",
            "https://basic.smartedu.cn/tchMaterial/detail?contentId=../etc/passwd",
            "https://basic.smartedu.cn/tchMaterial/detail",
        ):
            try:
                core.page_details_url(bad_url)
            except core.ResourceError:
                pass
            else:
                raise AssertionError(f"Expected ResourceError for {bad_url}")
        ok("SmartEdu URL routing & injection rejection verified")

        # 3. Mirror URL expansion & source PDF preference
        mirrors = core.storage_urls({
            "ti_storage": "cs_path:${ref-path}/edu_product/test.pdf",
        })
        assert len(mirrors) == 3
        assert mirrors[0] == "https://r1-ndr-private.ykt.cbern.com.cn/edu_product/test.pdf"
        assert "https://r2-ndr-private.ykt.cbern.com.cn/edu_product/test.pdf" in mirrors
        assert "https://r3-ndr-private.ykt.cbern.com.cn/edu_product/test.pdf" in mirrors

        chosen = core.select_item([
            {"ti_format": "pdf", "ti_storage": "https://r1-ndr.ykt.cbern.com.cn/transcoded.pdf"},
            {"ti_format": "pdf", "ti_is_source_file": True, "ti_storage": "https://r1-ndr.ykt.cbern.com.cn/source.pdf"},
            {"ti_format": "jpg", "ti_is_source_file": True, "ti_storage": "https://r1-ndr.ykt.cbern.com.cn/slide.jpg"},
        ])
        assert chosen is not None and chosen["ti_storage"].endswith("/source.pdf")
        ok("Mirror expansion & source PDF preference verified")

        # 4. Windows-safe filename sanitization
        assert core.safe_filename('a<b>c:d/e\\f|g?h*i', "pdf") == "a_b_c_d_e_f_g_h_i.pdf"
        assert core.safe_filename("CON", "pdf") == "_CON.pdf"
        assert core.safe_filename("nul.txt", "pdf") == "_nul.txt.pdf"
        assert len(core.safe_filename("x" * 200, "pdf")) <= 114
        ok("Windows filename sanitization verified")

        # 5. HTTPS -> HTTP redirect downgrade protection (mock session, zero network)
        class _FakeResp:
            status_code = 302
            headers = {"Location": "http://r1-ndr.ykt.cbern.com.cn/downgrade.pdf"}
            def close(self) -> None:
                pass

        class _FakeSession:
            def get(self, *_args, **_kwargs):
                return _FakeResp()
            def close(self) -> None:
                pass

        with core.SmartEduClient(session=_FakeSession()) as client:
            try:
                client.get("https://r1-ndr.ykt.cbern.com.cn/start.pdf")
            except core.ResourceError as err:
                assert "不安全" in str(err)
            else:
                raise AssertionError("HTTPS->HTTP downgrade redirect was not rejected")
        ok("HTTPS->HTTP downgrade redirect protection verified")
    except Exception as exc:
        fail(f"Core contract self-test failed: {exc}")


def check_git_hygiene() -> None:
    try:
        proc = subprocess.run(
            ["git", "ls-files"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except Exception:
        warn("Skipped git ls-files hygiene check (git unavailable)")
        return

    tracked = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    bad_pattern = re.compile(
        r"(^|/)(\.venv|\.idea|build|dist|__pycache__)/|\.(exe|zip|part|pyc|pyo|env)$|Jiaocai-Downlaoder\.py$",
        re.IGNORECASE,
    )
    offenders = [path for path in tracked if bad_pattern.search(path)]
    if offenders:
        fail(f"Disallowed build/artifact/typo files tracked in git: {', '.join(offenders)}")
    else:
        ok("Git tracked files clean (no build artifacts, secrets, or legacy typo files)")


def check_release_zip(zip_arg: str) -> None:
    zpath = Path(zip_arg)
    if not zpath.is_absolute():
        zpath = (REPO_ROOT / zpath).resolve()
    if not zpath.exists():
        fail(f"Release zip not found: {zpath}")
        return

    required = {"Jiaocai-Downloader.exe", "LICENSE", "THIRD_PARTY_NOTICES.md"}
    with zipfile.ZipFile(zpath, "r") as zf:
        names = set(zf.namelist())
    missing = sorted(required - names)
    extra = sorted(names - required)
    if missing:
        fail(f"Release zip missing required files: {', '.join(missing)}")
    else:
        ok(f"Release zip contains all required files: {', '.join(sorted(required))}")
    if extra:
        warn(f"Release zip has unexpected extra entries: {', '.join(extra)}")

    sha256 = hashlib.sha256(zpath.read_bytes()).hexdigest()
    size_mb = zpath.stat().st_size / (1024 * 1024)
    ok(f"Release zip digest: {zpath.name} ({size_mb:.2f} MB) SHA-256 = {sha256}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Jiaocai-Downloader invariants and optional release zip.")
    parser.add_argument("--zip", dest="zip_path", help="Optional path to Jiaocai-Downloader_vX.Y.Z_x64.zip")
    args = parser.parse_args()

    check_python_and_syntax()
    check_core_ui_isolation_and_ui_locks()
    check_legal_and_docs()
    check_core_contracts()
    check_git_hygiene()
    if args.zip_path:
        check_release_zip(args.zip_path)

    print()
    if FAILURES:
        print(f"Check FAILED ({len(FAILURES)} error(s), {len(WARNINGS)} warning(s)).", file=sys.stderr)
        return 1
    print(f"Check PASSED ({len(WARNINGS)} warning(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
