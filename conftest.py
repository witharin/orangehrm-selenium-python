"""Shared pytest fixtures and hooks (loaded automatically by pytest)."""
import allure  # attach files to Allure results
import pytest

from pages.dashboard_page import DashboardPage
from pages.employee_page import EmployeePage
from pages.leave_page import LeavePage
from pages.login_page import LoginPage
from utils import config
from utils.data_factory import new_employee, unique_suffix
from utils.driver_factory import create_driver


def pytest_addoption(parser):
    """Add a --headed switch to watch the browser."""
    parser.addoption("--headed", action="store_true", help="show the browser window")


@pytest.fixture
def driver(request):
    """A fresh browser for every test, so tests stay independent."""
    headless = config.HEADLESS and not request.config.getoption("--headed")
    browser = create_driver(headless=headless)
    yield browser  # the test runs here
    browser.quit()  # always runs, even when the test fails


@pytest.fixture
def login_page(driver):
    """The login screen, already open."""
    return LoginPage(driver).open()


@pytest.fixture
def dashboard(login_page):
    """Log in with valid credentials and return the dashboard."""
    login_page.login(config.USERNAME, config.PASSWORD)
    page = DashboardPage(login_page.driver)
    page.wait_for_url("/dashboard")
    page.wait_for_loader()
    return page


@pytest.fixture
def employee_page(dashboard):
    """Logged-in session on the employee list."""
    return EmployeePage(dashboard.driver).open()


@pytest.fixture
def leave_page(dashboard):
    """Logged-in session, ready to open any Leave screen."""
    return LeavePage(dashboard.driver)


@pytest.fixture
def employee_data(employee_page):
    """Unique employee data; removes the record afterwards if it was saved."""
    employee = new_employee()
    yield employee
    employee_page.open()
    employee_page.search_by_id(employee.employee_id)
    if employee_page.result_rows():  # still there, so clean up
        employee_page.delete_row(employee.employee_id)
        employee_page.toast_text()  # wait until the delete is confirmed


@pytest.fixture
def created_employee(employee_page, employee_data):
    """An employee that already exists when the test starts."""
    employee_page.add_employee(employee_data)
    return employee_data


@pytest.fixture
def leave_type_name(leave_page):
    """Unique leave type name; removes the record afterwards if it was saved."""
    name = f"Auto Leave {unique_suffix()}"
    yield name
    leave_page.open_leave_types()
    leave_page.wait_for_loader()
    if leave_page.driver.find_elements(*leave_page.row_with_text(name)):
        leave_page.delete_leave_type(name)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """When a test fails, attach a screenshot to both reports."""
    outcome = yield
    report = outcome.get_result()
    browser = item.funcargs.get("driver")  # None if the test uses no browser
    if report.failed and browser:
        try:
            png = browser.get_screenshot_as_png()
            allure.attach(png, name="failure", attachment_type=allure.attachment_type.PNG)
            html_plugin = item.config.pluginmanager.getplugin("html")
            if html_plugin:
                image = browser.get_screenshot_as_base64()
                report.extras = getattr(report, "extras", []) + [html_plugin.extras.png(image)]
        except Exception as error:  # a screenshot problem must not hide the real failure
            print(f"Could not capture screenshot: {error}")
