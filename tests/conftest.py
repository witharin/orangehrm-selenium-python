"""Fixtures for API and hybrid tests. Browser fixtures live in the root conftest.py."""
import pytest

from api.client import ApiClient
from api.employee_api import EmployeeApi
from api.leave_type_api import LeaveTypeApi
from pages.login_page import LoginPage
from utils.data_factory import new_employee, unique_suffix


@pytest.fixture
def api():
    """A logged-in HTTP session."""
    client = ApiClient().login()
    yield client
    client.session.close()  # release network connections


@pytest.fixture
def anonymous_api():
    """An HTTP session that never logs in."""
    client = ApiClient()
    yield client
    client.session.close()


@pytest.fixture
def employee_api(api):
    return EmployeeApi(api)


@pytest.fixture
def leave_type_api(api):
    return LeaveTypeApi(api)


@pytest.fixture
def new_employee_data(employee_api):
    """Unique employee data (not saved yet); deletes the record afterwards."""
    employee = new_employee()
    yield employee
    matches = employee_api.search(employee.employee_id)
    if matches:  # still exists, so clean up
        response = employee_api.delete(*[item["empNumber"] for item in matches])
        response.raise_for_status()  # report cleanup problems


@pytest.fixture
def saved_employee(employee_api, new_employee_data):
    """An employee created through the API. Returns (data, emp_number)."""
    response = employee_api.create(new_employee_data)
    assert response.status_code == 200, response.text  # setup must succeed
    return new_employee_data, response.json()["data"]["empNumber"]


@pytest.fixture
def new_leave_type_name(leave_type_api):
    """Unique leave type name; deletes the record afterwards."""
    name = f"Api Leave {unique_suffix()}"
    yield name
    leftover = leave_type_api.find_by_name(name)
    if leftover:
        leave_type_api.delete(leftover["id"]).raise_for_status()


@pytest.fixture
def signed_in_driver(driver, api):
    """A browser that reuses the API session, skipping the UI login form."""
    LoginPage(driver).open()  # cookies can only be set on a loaded domain
    driver.delete_all_cookies()  # drop the anonymous session
    for cookie in api.session.cookies:
        driver.add_cookie({"name": cookie.name, "value": cookie.value, "path": cookie.path})
    return driver
