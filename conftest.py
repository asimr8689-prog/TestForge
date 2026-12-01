"""
Root conftest: fixtures for browser/context/page management, the local demo
app server, screenshot-on-failure capture, console error collection, and the
hooks that drive the lightweight HTML report.
"""
from __future__ import annotations

import json
import socket
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))

from config.settings import settings  # noqa: E402
from utils.logger import get_logger  # noqa: E402

log = get_logger("conftest")

SCREENSHOTS_DIR = ROOT / settings.screenshots_dir
REPORTS_DIR = ROOT / settings.reports_dir
SCREENSHOTS_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------------------------------
# Demo application server (session-scoped, auto-started)
# ---------------------------------------------------------------------------

def _port_open(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex((host, port)) == 0


@pytest.fixture(scope="session", autouse=True)
def demo_app_server():
    """Starts the Flask demo app in a background thread for the whole test
    session, unless it is already running (e.g. started manually)."""
    host, port = settings.app_host, settings.app_port

    if _port_open(host, port):
        log.info("Demo app already running at %s:%s, reusing it", host, port)
        yield
        return

    import app as app_module  # imported lazily so sys.path above is in effect

    server_thread = threading.Thread(
        target=app_module.app.run,
        kwargs={"host": host, "port": port, "debug": False, "use_reloader": False},
        daemon=True,
    )
    server_thread.start()

    deadline = time.time() + 10
    while time.time() < deadline:
        if _port_open(host, port):
            break
        time.sleep(0.1)
    else:
        raise RuntimeError(f"Demo app did not start on {host}:{port} in time")

    log.info("Demo app started at http://%s:%s", host, port)
    yield
    # Daemon thread; process exit tears it down. Nothing to clean up explicitly.


@pytest.fixture(autouse=True)
def reset_app_state():
    """Resets in-memory app state before every test for isolation."""
    import urllib.request

    url = f"{settings.base_url}/api/reset"
    try:
        urllib.request.urlopen(urllib.request.Request(url, method="POST"), timeout=5)
    except Exception as exc:  # pragma: no cover - defensive
        log.warning("Could not reset app state: %s", exc)
    yield


# ---------------------------------------------------------------------------
# Playwright browser / context / page fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance):
    browser_type = getattr(playwright_instance, settings.browser_name)
    browser = browser_type.launch(headless=settings.headless, slow_mo=settings.slow_mo_ms)
    yield browser
    browser.close()


@pytest.fixture
def context(browser):
    ctx = browser.new_context()
    ctx.set_default_timeout(settings.default_timeout_ms)
    ctx.set_default_navigation_timeout(settings.navigation_timeout_ms)
    yield ctx
    ctx.close()


@pytest.fixture
def page(context):
    pg = context.new_page()

    console_errors: list[str] = []
    pg.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    pg.on("pageerror", lambda exc: console_errors.append(str(exc)))
    pg._console_errors = console_errors  # type: ignore[attr-defined]

    yield pg
    pg.close()


# ---------------------------------------------------------------------------
# Screenshot-on-failure + lightweight HTML report
# ---------------------------------------------------------------------------

_RESULTS: list[dict] = []


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    record = {
        "nodeid": item.nodeid,
        "name": item.name,
        "outcome": report.outcome,
        "duration": round(report.duration, 3),
        "markers": [m.name for m in item.iter_markers()],
        "longrepr": str(report.longrepr) if report.failed else "",
        "screenshot": None,
        "console_errors": [],
    }

    page = item.funcargs.get("page")

    if report.failed and page is not None:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in item.name)
        filename = f"{safe_name}_{timestamp}.png"
        path = SCREENSHOTS_DIR / filename
        try:
            page.screenshot(path=str(path), full_page=True)
            record["screenshot"] = f"{settings.screenshots_dir}/{filename}"
            log.info("Saved failure screenshot: %s", path)
        except Exception as exc:  # pragma: no cover - defensive
            log.warning("Could not capture screenshot for %s: %s", item.name, exc)

    if page is not None:
        record["console_errors"] = list(getattr(page, "_console_errors", []))

    _RESULTS.append(record)


def pytest_sessionfinish(session, exitstatus):
    _write_html_report(_RESULTS)
    _write_json_report(_RESULTS)


def _write_json_report(results: list[dict]):
    summary = _summarize(results)
    data = {"summary": summary, "results": results}
    (REPORTS_DIR / "report.json").write_text(json.dumps(data, indent=2))


def _summarize(results: list[dict]) -> dict:
    passed = sum(1 for r in results if r["outcome"] == "passed")
    failed = sum(1 for r in results if r["outcome"] == "failed")
    skipped = sum(1 for r in results if r["outcome"] == "skipped")
    total_duration = sum(r["duration"] for r in results)
    return {
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "duration_seconds": round(total_duration, 3),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
    }


def _write_html_report(results: list[dict]):
    """Lightweight, dependency-free HTML report (pytest-html substitute)."""
    summary = _summarize(results)

    def esc(text: str) -> str:
        return (
            str(text)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

    rows = []
    for r in results:
        css_class = {"passed": "pass", "failed": "fail", "skipped": "skip"}.get(r["outcome"], "")
        shot_html = (
            f'<a href="{esc(r["screenshot"])}" target="_blank">view</a>' if r["screenshot"] else "-"
        )
        console_html = "<br>".join(esc(e) for e in r["console_errors"][:5]) or "-"
        failure_html = f'<pre class="failure">{esc(r["longrepr"])}</pre>' if r["longrepr"] else ""
        rows.append(f"""
        <tr class="{css_class}">
            <td>{esc(r['nodeid'])}</td>
            <td class="status">{esc(r['outcome'].upper())}</td>
            <td>{', '.join(r['markers']) or '-'}</td>
            <td>{r['duration']}s</td>
            <td>{shot_html}</td>
            <td>{console_html}</td>
        </tr>
        {f'<tr class="{css_class}"><td colspan="6">{failure_html}</td></tr>' if failure_html else ''}
        """)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>TestForge Test Report</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, Roboto, Arial, sans-serif; margin: 2rem; color: #1c2430; }}
  h1 {{ margin-bottom: 0.25rem; }}
  .meta {{ color: #7a8595; margin-bottom: 1.5rem; }}
  .summary {{ display: flex; gap: 1rem; margin-bottom: 1.5rem; }}
  .summary div {{ padding: 0.75rem 1.25rem; border-radius: 8px; font-weight: 600; }}
  .summary .total {{ background: #eef1f6; }}
  .summary .passed {{ background: #e3f6e9; color: #1e7b3c; }}
  .summary .failed {{ background: #fbe7e5; color: #b4302a; }}
  .summary .skipped {{ background: #fff6e0; color: #92700f; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th, td {{ text-align: left; padding: 0.6rem; border-bottom: 1px solid #e2e6ec;
            font-size: 0.9rem; vertical-align: top; }}
  tr.fail .status {{ color: #b4302a; font-weight: 700; }}
  tr.pass .status {{ color: #1e7b3c; font-weight: 700; }}
  tr.skip .status {{ color: #92700f; font-weight: 700; }}
  pre.failure {{ background: #fbe7e5; padding: 0.75rem; border-radius: 6px;
                 white-space: pre-wrap; font-size: 0.8rem; }}
</style>
</head>
<body>
<h1>TestForge Test Report</h1>
<p class="meta">Generated {esc(summary['generated_at'])} &middot; duration {summary['duration_seconds']}s</p>
<div class="summary">
  <div class="total">Total: {summary['total']}</div>
  <div class="passed">Passed: {summary['passed']}</div>
  <div class="failed">Failed: {summary['failed']}</div>
  <div class="skipped">Skipped: {summary['skipped']}</div>
</div>
<table>
<thead><tr><th>Test</th><th>Result</th><th>Markers</th><th>Duration</th>
<th>Screenshot</th><th>Console errors</th></tr></thead>
<tbody>
{''.join(rows)}
</tbody>
</table>
</body>
</html>"""
    (REPORTS_DIR / "report.html").write_text(html)
    log.info("HTML report written to %s", REPORTS_DIR / "report.html")
