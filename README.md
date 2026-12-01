# TestForge — Browser & UI Automation Framework

A portfolio-ready end-to-end UI testing framework built with **Playwright +
Pytest**, exercised against a small purpose-built Flask demo shop. It
demonstrates the Page Object Model, reusable fixtures, test grouping,
screenshot-on-failure capture, console error collection, and CI-ready
reporting.

## 1. Project overview and architecture

```
45_TestForge/
├── app/                 # Demo "shop" application (system under test)
│   ├── app.py           # Flask routes: auth, catalog, cart, checkout
│   ├── templates/       # Jinja2 templates with data-testid hooks
│   └── static/          # CSS/JS
├── pages/               # Page Object Model classes
│   ├── base_page.py     # Shared navigation + explicit-wait helpers
│   ├── login_page.py, register_page.py, products_page.py, ...
│   └── nav_bar.py        # Header/nav assertions shared across tests
├── tests/               # Test suites, grouped with pytest markers
│   ├── test_login.py, test_registration.py, test_navigation.py, ...
│   ├── test_cart.py, test_checkout.py, test_purchase_journey.py
│   └── test_boundary.py  # Invalid-input / edge-case coverage
├── config/settings.py    # Centralized, env-var-driven configuration
├── utils/                # Logger + test-data generators
├── conftest.py           # Browser/page fixtures, app server bootstrap,
│                          # screenshot-on-failure hook, HTML/JSON reporter
├── reports/               # Generated HTML/JSON/JUnit reports (sample included)
├── screenshots/           # Failure screenshots land here
├── .github/workflows/ci.yml
├── pytest.ini, ruff.toml, requirements.txt
```

**How it fits together:** `conftest.py` starts the Flask demo app in a
background thread once per test session (or reuses one already running),
launches a single shared Playwright `browser`, and hands each test a fresh
`context`/`page`. Page Objects in `pages/` wrap `data-testid` locators so
tests read as user actions ("log in", "add to cart") instead of raw
selectors. Every test gets the in-memory app state reset via `/api/reset`
before it runs, so tests are independent and repeatable.

## 2. Installation

```bash
cd 45_TestForge
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Installing Playwright browsers

```bash
python -m playwright install chromium        # primary, always required
python -m playwright install firefox webkit   # optional, where supported
```

If Firefox/WebKit binaries cannot be installed in your environment, the
framework still runs fully on Chromium — set `BROWSER=chromium` (the
default) and skip the other two.

## 4. Starting the demo application

You normally **don't need to start it manually** — `conftest.py` boots it
automatically for the test session and shuts it down when the process
exits. To run it standalone (e.g. to click through it yourself):

```bash
python app/app.py
# then open http://127.0.0.1:5000
```

Demo login: `testuser` / `Password123!`.

## 5. Running all tests

```bash
pytest
```

Useful environment variables (all optional, see `config/settings.py`):

| Variable | Default | Purpose |
|---|---|---|
| `BASE_URL` | `http://127.0.0.1:5000` | App URL under test |
| `BROWSER` | `chromium` | `chromium`, `firefox`, or `webkit` |
| `HEADLESS` | `true` | Set `false` to watch the browser |
| `SLOW_MO_MS` | `0` | Slow down actions for debugging |
| `LOG_LEVEL` | `INFO` | Framework log verbosity |

Example — watch the run in Firefox, slowed down:

```bash
HEADLESS=false BROWSER=firefox SLOW_MO_MS=250 pytest tests/test_purchase_journey.py
```

## 6. Running smoke and regression tests separately

Tests are grouped with markers declared in `pytest.ini`:

```bash
pytest -m smoke        # fast, high-value checks
pytest -m regression   # broader coverage
pytest -m validation   # form validation / boundary cases specifically
```

A given test can (and some do) carry more than one marker, e.g. the full
purchase journey is tagged both `smoke` and `regression`.

## 7. Generating reports

Reports are generated automatically at the end of every run (via a
`pytest_sessionfinish` hook in `conftest.py`) — no extra flags needed:

- `reports/report.html` — a self-contained, dependency-free HTML report
  (pass/fail/skip summary, per-test duration, markers, failure details, and
  links to failure screenshots). `pytest-html` was not available in this
  environment, so this lightweight equivalent was built instead, using only
  the standard library.
- `reports/report.json` — the same data as structured JSON.
- `reports/junit.xml` — standard JUnit XML (pass `--junitxml=reports/junit.xml`),
  used by CI and most test dashboards.

A sample report from a full passing run is committed under `reports/` so
you can see the output format without running anything first.

## 8. Viewing failure screenshots

Any test that fails and used the `page` fixture automatically gets a
full-page screenshot saved to `screenshots/<test-name>_<timestamp>.png`,
linked directly from the row for that test in `reports/report.html`.
Console errors captured from the browser during the test are listed
alongside it.

## 9. CI workflow

`.github/workflows/ci.yml` runs on every push/PR to `main`:

1. Checks out the repo, sets up Python, installs dependencies.
2. Installs Playwright's Chromium browser (`--with-deps`).
3. Lints the project with **Ruff**.
4. Runs the `smoke` suite, then the `regression` suite, then the full suite.
5. Uploads `reports/` and any `screenshots/` as workflow artifacts, even if
   a step fails, so results are inspectable from the Actions run.

## 10. Known limitations

- **Firefox/WebKit**: this framework was developed and verified in an
  environment with network access restricted to already-installed
  packages. Only the Chromium browser binary was available, so Firefox and
  WebKit test execution could not be verified here, even though the
  framework and fixtures (`config/settings.py` → `BROWSER` env var) fully
  support them. CI installs all three; locally, run
  `playwright install firefox webkit` if you want to exercise them.
- **`pytest-html`**: not installable in this environment (no package
  registry access), so a lightweight built-in HTML/JSON reporter was
  implemented in `conftest.py` instead. It covers the same core needs
  (summary counts, durations, failure details, screenshot links) without
  extra dependencies.
- **Demo app state**: the shop's "database" is an in-memory Python dict,
  reset between tests via `/api/reset`. This keeps the framework
  dependency-free but means the app's data does not persist across process
  restarts — expected and by design for a test fixture, not a real product.
- **Security**: the demo app's checkout "payment" step is a UI-only stub
  (no real payment processing, no real card fields) — intentional, since
  the goal is exercising UI automation, not building a production store.
