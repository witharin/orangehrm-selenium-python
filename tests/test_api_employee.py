"""Employee API: create, read, update, delete and validation."""
from dataclasses import replace  # copy a dataclass with one field changed

import pytest

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_create_employee_returns_saved_values(employee_api, new_employee_data):
    response = employee_api.create(new_employee_data)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["firstName"] == new_employee_data.first_name
    assert data["lastName"] == new_employee_data.last_name
    assert data["employeeId"] == new_employee_data.employee_id
    assert isinstance(data["empNumber"], int)  # server assigned a number


def test_get_employee_by_number(employee_api, saved_employee):
    employee, emp_number = saved_employee
    response = employee_api.get(emp_number)
    assert response.status_code == 200
    assert response.json()["data"]["employeeId"] == employee.employee_id


def test_search_by_employee_id(employee_api, saved_employee):
    employee, emp_number = saved_employee
    matches = employee_api.search(employee.employee_id)
    assert [item["empNumber"] for item in matches] == [emp_number]  # exactly one


def test_update_last_name(employee_api, saved_employee):
    employee, emp_number = saved_employee
    changed = replace(employee, last_name="Updated")
    assert employee_api.update(emp_number, changed).status_code == 200
    data = employee_api.get(emp_number).json()["data"]  # read it back
    assert data["lastName"] == "Updated"
    assert data["employeeId"] == employee.employee_id  # unchanged


def test_delete_employee(employee_api, saved_employee):
    employee, emp_number = saved_employee
    assert employee_api.delete(emp_number).status_code == 200
    assert employee_api.search(employee.employee_id) == []


def test_blank_names_are_rejected(employee_api, new_employee_data):
    blank = replace(new_employee_data, first_name="", last_name="")
    response = employee_api.create(blank)
    assert response.status_code == 422  # validation error
    invalid = response.json()["error"]["data"]["invalidParamKeys"]
    assert {"firstName", "lastName"} <= set(invalid)


def test_duplicate_employee_id_is_rejected(employee_api, saved_employee):
    employee, _ = saved_employee
    response = employee_api.create(employee)  # same ID again
    assert response.status_code == 422
    assert "employeeId" in response.json()["error"]["data"]["invalidParamKeys"]
    assert len(employee_api.search(employee.employee_id)) == 1  # no second record
