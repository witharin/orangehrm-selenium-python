"""API authentication. No browser needed."""
import pytest

from api.client import ApiError
from api.employee_api import EmployeeApi
from api.leave_type_api import LeaveTypeApi
from utils import config

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_logged_in_session_can_read_data(api):
    response = api.request("GET", EmployeeApi.PATH)
    assert response.status_code == 200
    assert "data" in response.json()


@pytest.mark.parametrize("username, password", [
    pytest.param(config.USERNAME, "wrong-password", id="wrong-password"),
    pytest.param("no-such-user", config.PASSWORD, id="unknown-user"),
])
def test_bad_credentials_cannot_log_in(anonymous_api, username, password):
    with pytest.raises(ApiError):  # login must be refused
        anonymous_api.login(username, password)
    # And the session must still have no access
    assert anonymous_api.request("GET", EmployeeApi.PATH).status_code == 401


@pytest.mark.parametrize("path", [
    pytest.param(EmployeeApi.PATH, id="employees"),
    pytest.param(LeaveTypeApi.PATH, id="leave-types"),
])
def test_anonymous_request_is_unauthorized(anonymous_api, path):
    assert anonymous_api.request("GET", path).status_code == 401
