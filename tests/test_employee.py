"""Employee management (PIM): create, search, update, delete."""
import pytest

pytestmark = pytest.mark.employee


@pytest.mark.smoke
def test_add_employee_and_find_by_id(employee_page, employee_data):
    employee_page.add_employee(employee_data)
    employee_page.open()
    employee_page.search_by_id(employee_data.employee_id)
    rows = employee_page.result_rows()
    assert len(rows) == 1  # the ID is unique
    assert employee_data.first_name in rows[0]
    assert employee_data.last_name in rows[0]


def test_add_employee_requires_names(employee_page):
    employee_page.open_add_form().save()  # submit a blank form
    assert employee_page.name_errors() == ("Required", "Required")


def test_duplicate_employee_id_is_rejected(employee_page, created_employee):
    employee_page.open_add_form()
    employee_page.fill_employee(created_employee)  # reuse an ID that exists
    assert employee_page.error_for("Employee Id") == "Employee Id already exists"


def test_cancel_does_not_create_employee(employee_page, employee_data):
    employee_page.open_add_form()
    employee_page.fill_employee(employee_data)
    employee_page.cancel()
    employee_page.search_by_id(employee_data.employee_id)
    assert employee_page.result_rows() == []  # nothing was saved


def test_edit_employee_last_name(employee_page, created_employee):
    # The fixture leaves us on the new employee's details page
    employee_page.update_last_name("Updated")
    assert "Successfully Updated" in employee_page.toast_text()
    employee_page.open()
    employee_page.search_by_id(created_employee.employee_id)
    assert "Updated" in employee_page.result_rows()[0]


def test_delete_employee(employee_page, created_employee):
    employee_page.delete_employee(created_employee.employee_id)
    assert "Successfully Deleted" in employee_page.toast_text()
    employee_page.open()
    employee_page.search_by_id(created_employee.employee_id)
    assert employee_page.result_rows() == []


def test_search_unknown_id_finds_nothing(employee_page):
    employee_page.search_by_id("ZZ-NONE-1")
    assert employee_page.result_rows() == []


def test_reset_clears_search_filter(employee_page):
    employee_page.search_by_id("ZZ-NONE-2")
    employee_page.reset_search()
    assert employee_page.search_id_value() == ""
