"""Hybrid tests: one layer performs the action, the other verifies it."""
import pytest

from pages.dashboard_page import DashboardPage
from pages.employee_page import EmployeePage
from pages.leave_page import LeavePage

pytestmark = pytest.mark.hybrid


@pytest.mark.smoke
def test_api_session_opens_dashboard_without_ui_login(signed_in_driver):
    dashboard = DashboardPage(signed_in_driver).open()
    assert dashboard.header_text() == "Dashboard"


@pytest.mark.smoke
def test_employee_created_by_api_appears_in_ui(signed_in_driver, saved_employee):
    employee, _ = saved_employee  # arrange: API
    page = EmployeePage(signed_in_driver).open()  # act: UI
    page.search_by_id(employee.employee_id)
    rows = page.result_rows()
    assert len(rows) == 1  # assert: UI
    assert employee.first_name in rows[0]


def test_employee_created_in_ui_is_returned_by_api(
        signed_in_driver, employee_api, new_employee_data):
    EmployeePage(signed_in_driver).add_employee(new_employee_data)  # act: UI
    matches = employee_api.search(new_employee_data.employee_id)  # assert: API
    assert len(matches) == 1
    assert matches[0]["firstName"] == new_employee_data.first_name


def test_ui_edit_is_saved_on_server(signed_in_driver, employee_api, saved_employee):
    employee, emp_number = saved_employee
    page = EmployeePage(signed_in_driver)
    page.open(f"/pim/viewPersonalDetails/empNumber/{emp_number}")  # jump straight there
    # Wait for the stored values to load, or they would overwrite our typing
    page.wait.until(lambda d: page.value_of(page.LAST_NAME) == employee.last_name)
    page.update_last_name("EditedInUi")
    assert "Successfully Updated" in page.toast_text()  # save has finished
    assert employee_api.get(emp_number).json()["data"]["lastName"] == "EditedInUi"


def test_ui_delete_removes_record_on_server(signed_in_driver, employee_api, saved_employee):
    employee, _ = saved_employee
    page = EmployeePage(signed_in_driver)
    page.delete_employee(employee.employee_id)
    assert "Successfully Deleted" in page.toast_text()  # delete has finished
    assert employee_api.search(employee.employee_id) == []


def test_leave_type_created_by_api_appears_in_ui(
        signed_in_driver, leave_type_api, new_leave_type_name):
    assert leave_type_api.create(new_leave_type_name).status_code == 200
    page = LeavePage(signed_in_driver).open_leave_types()
    assert page.has_leave_type(new_leave_type_name)
