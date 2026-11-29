![UI Tests](https://github.com/witharin/orangehrm-selenium-python/actions/workflows/ui-tests.yml/badge.svg)
# OrangeHRM UI Automation

Selenium + Python + pytest + Page Object Model. 30 tests across login, dashboard,
employee management (PIM) and leave.

Application under test: [OrangeHRM demo](https://opensource-demo.orangehrmlive.com)
(`Admin` / `admin123`, public demo credentials).

## Quick start

Needs Python 3.10+ and Google Chrome.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest                             # all tests, headless
```

Selenium Manager downloads the matching ChromeDriver on first run.

## Common commands

```bash
pytest -m smoke                    # critical path only
pytest -m employee                 # one module: login, dashboard, employee, leave
pytest tests/test_login.py         # one file
pytest -k logout                   # tests whose name matches
pytest --headed                    # watch the browser
```

## Reports

- HTML: open `reports/report.html` (written on every run).
- Allure (needs the [Allure CLI](https://allurereport.org/docs/install/)):
  `allure serve reports/allure-results`
- Failed tests get a screenshot attached to both reports.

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
pages/        Page objects: locators and actions, no assertions
tests/        Test scenarios and assertions, no locators
utils/        config.py, driver_factory.py, data_factory.py
conftest.py   Fixtures (browser, login, test data cleanup), failure screenshots
pytest.ini    Pytest options and markers
reports/      Generated output (git-ignored)
```

## Test coverage

| File | Tests | Covers |
|---|---|---|
| `test_login.py` | 8 | valid, invalid (3 data sets), required fields, forgot password, logout, protected URL |
| `test_dashboard.py` | 7 | widgets, side menu, navigation (3 data sets), menu search, user menu |
| `test_employee.py` | 8 | add, required fields, duplicate ID, cancel, edit, delete, empty search, reset |
| `test_leave.py` | 7 | list, tabs, date validation, reset, assign validation, leave type validation, add/delete |

## Design decisions

- **Page Object Model:** a UI change is fixed in one page class.
- **Explicit waits only:** no `time.sleep`, no implicit waits.
- **Independent tests:** each gets a new browser and can run alone.
- **Own test data:** unique names, removed by fixtures even when a test fails.

## Verification status and limits

- Verified against a **self-hosted OrangeHRM OS 5.8** with headless Chrome on Linux.
- Runs in **GitHub Actions** (Ubuntu) against the **public demo**.
- The public demo is shared: other users can change the password, language or data, and it can be slow, so occasional timeouts are possible. 
  Raise `TIMEOUT` if needed.
- Tests assert English text.
- A self-hosted instance needs two things first: a saved Leave Period
  (Leave > Configure > Leave Period) and a login that is not forced to change
  `admin123` (password strength enforcement off).
