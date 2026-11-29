"""Leave module. Requires a configured Leave Period (the public demo has one)."""
from datetime import timedelta

import pytest

pytestmark = pytest.mark.leave


@pytest.mark.smoke
def test_leave_list_loads(leave_page):
    leave_page.open_leave_list()
    assert leave_page.header_text() == "Leave"


def test_leave_module_has_navigation_tabs(leave_page):
    leave_page.open_leave_list()
    tabs = leave_page.tabs()
    for expected in ("Apply", "My Leave", "Leave List", "Assign Leave"):
        assert expected in tabs


def test_to_date_before_from_date_is_rejected(leave_page):
    leave_page.open_leave_list()
    # Read the default start date, then choose the day before it
    start = leave_page.parse_date("From Date", leave_page.from_date())
    leave_page.set_date("To Date", start - timedelta(days=1))
    assert leave_page.error_for("To Date") == "To date should be after from date"


def test_reset_restores_default_from_date(leave_page):
    leave_page.open_leave_list()
    default = leave_page.from_date()
    changed = leave_page.parse_date("From Date", default) + timedelta(days=1)
    leave_page.set_date("From Date", changed)
    assert leave_page.from_date() != default  # the edit took effect
    leave_page.reset()
    leave_page.wait.until(lambda d: leave_page.from_date() == default)
    assert leave_page.from_date() == default


def test_assign_leave_requires_mandatory_fields(leave_page):
    errors = leave_page.open_assign_leave().submit_empty_assignment()
    assert errors == ["Required"] * 4  # employee, type, from date, to date


def test_leave_type_name_is_required(leave_page):
    leave_page.start_new_leave_type().save_leave_type("")
    assert leave_page.error_for("Name") == "Required"


def test_add_and_delete_leave_type(leave_page, leave_type_name):
    leave_page.add_leave_type(leave_type_name)
    assert leave_page.has_leave_type(leave_type_name)
    leave_page.delete_leave_type(leave_type_name)
    assert "Successfully Deleted" in leave_page.toast_text()
