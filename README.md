# OrangeHRM UI + API Test Automation

![Automated Tests](https://github.com/witharin/orangehrm-selenium-python/actions/workflows/ui-tests.yml/badge.svg)

Python + Selenium + pytest + Requests + Page Object Model. **51 tests** (30 UI, 15 API,
6 hybrid) across login, dashboard, employee management (PIM) and leave.

Application under test: [OrangeHRM demo](https://opensource-demo.orangehrmlive.com)
(`Admin` / `admin123`, public demo credentials).

## Quick start

Needs Python 3.10+ and Google Chrome.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest                             # all 51 tests, headless
```

Selenium Manager downloads the matching ChromeDriver on first run.

## Common commands

```bash
pytest -m smoke                    # critical path only (9 tests)
pytest -m api                      # API tests only, no browser (fast)
pytest -m hybrid                   # API + UI combined
pytest -m "not api and not hybrid" # UI tests only
pytest -m employee                 # one UI module: login, dashboard, employee, leave
pytest tests/test_login.py         # one file
pytest -k logout                   # tests whose name matches
pytest --headed                    # watch the browser
```

## Test layers

| Layer | Tests | How it works |
|---|---|---|
| UI | 30 | Selenium drives the browser through page objects |
| API | 15 | `requests` calls OrangeHRM's web API after a real login (CSRF token + session cookie) |
| Hybrid | 6 | One layer performs the action, the other verifies it |

Hybrid examples: create an employee by API and check it in the UI; add one in the UI and
confirm the server stored it through the API. API-created sessions are also reused in the
browser, so these tests skip the UI login form.

## Reports

- HTML: open `reports/report.html` (written on every run).
- Allure (needs the [Allure CLI](https://allurereport.org/docs/install/)):
  `allure serve reports/allure-results`
- Failed UI tests get a screenshot attached to both reports.
- In CI, reports are uploaded as the `test-reports` artifact.

## Configuration

| Variable | Default |
|---|---|
| `BASE_URL` | `https://opensource-demo.orangehrmlive.com` |
| `OHRM_USERNAME` / `OHRM_PASSWORD` | `Admin` / `admin123` |
| `HEADLESS` | `true` |
| `TIMEOUT` | `30` (seconds) |
| `CHROME_BINARY`, `CHROMEDRIVER_PATH` | empty (auto-detect) |

Example: `BASE_URL=http://localhost:8080 pytest`

## Structure

```
api/          API layer: login session (client.py) and one class per endpoint group
pages/        Page objects: locators and actions, no assertions
tests/        Test scenarios and assertions, no locators
              conftest.py = API and hybrid fixtures
utils/        config.py, driver_factory.py, data_factory.py
conftest.py   Browser, login and test data fixtures, failure screenshots
pytest.ini    Pytest options and markers (smoke, login, dashboard, employee, leave, api, hybrid)
.github/      GitHub Actions workflow
reports/      Generated output (git-ignored)
```

## Test coverage

| File | Tests | Covers |
|---|---|---|
| `test_login.py` | 8 | valid, invalid (3 data sets), required fields, forgot password, logout, protected URL |
| `test_dashboard.py` | 7 | widgets, side menu, navigation (3 data sets), menu search, user menu |
| `test_employee.py` | 8 | add, required fields, duplicate ID, cancel, edit, delete, empty search, reset |
| `test_leave.py` | 7 | list, tabs, date validation, reset, assign validation, leave type validation, add/delete |
| `test_api_auth.py` | 5 | logged-in access, bad credentials (2), anonymous requests rejected (2) |
| `test_api_employee.py` | 7 | create, get, search, update, delete, blank names (422), duplicate ID (422) |
| `test_api_leave_type.py` | 3 | create, duplicate name (422), delete |
| `test_hybrid.py` | 6 | API session in browser, API-to-UI and UI-to-API checks for employees, leave type created by API shown in UI |

## Design decisions

- **Page Object Model:** a UI change is fixed in one page class.
- **Explicit waits only:** no `time.sleep`, no implicit waits.
- **Independent tests:** each test sets up its own data and can run alone.
- **Own test data:** unique names, removed by fixtures even when a test fails.
- **API for setup and checks:** faster and less flaky than clicking through forms;
  the UI is used for the behaviour under test.
- **Logged retry:** the login page reloads up to 3 times if the form does not appear,
  so slow servers do not hide real failures.

## Continuous integration

GitHub Actions (`.github/workflows/ui-tests.yml`) runs the full suite on push and pull
request to `main`, on manual trigger and nightly. Despite the file name, it runs all
51 tests.

## Verification status and limits

- Verified against a **self-hosted OrangeHRM OS 5.8** with headless Chrome on Linux.
- Runs in **GitHub Actions** (Ubuntu) against the **public demo**.
- The public demo is shared: other users can change the password, language or data, and
  it can be slow, so occasional timeouts are possible. Raise `TIMEOUT` if needed.
- API tests use OrangeHRM's internal web API (the one its own UI uses), not a published
  contract, so a different OrangeHRM version may need adjustments.
- Tests assert English text.
- A self-hosted instance needs a saved Leave Period (Leave > Configure > Leave Period).
  Pass your admin password with `OHRM_PASSWORD`; a strong one avoids the forced
  password change.
