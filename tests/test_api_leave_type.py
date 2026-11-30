"""Leave type API."""
import pytest

pytestmark = pytest.mark.api


def test_create_leave_type(leave_type_api, new_leave_type_name):
    response = leave_type_api.create(new_leave_type_name)
    assert response.status_code == 200
    assert leave_type_api.find_by_name(new_leave_type_name) is not None


def test_duplicate_leave_type_is_rejected(leave_type_api, new_leave_type_name):
    assert leave_type_api.create(new_leave_type_name).status_code == 200
    response = leave_type_api.create(new_leave_type_name)  # same name again
    assert response.status_code == 422
    assert "name" in response.json()["error"]["data"]["invalidParamKeys"]


def test_delete_leave_type(leave_type_api, new_leave_type_name):
    created = leave_type_api.create(new_leave_type_name).json()["data"]
    assert leave_type_api.delete(created["id"]).status_code == 200
    assert leave_type_api.find_by_name(new_leave_type_name) is None
