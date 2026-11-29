"""Login and logout scenarios."""
import pytest

from pages.dashboard_page import DashboardPage
from utils import config

pytestmark = pytest.mark.login  # tag every test in this file


@pytest.mark.smoke
def test_valid_login_opens_dashboard(login_page):
    login_page.login(config.USERNAME, config.PASSWORD)
    dashboard = DashboardPage(login_page.driver)
    dashboard.wait_for_url("/dashboard")
    assert dashboard.header_text() == "Dashboard"


# Data-driven: one test function, three bad credential pairs
@pytest.mark.parametrize("username, password", [
    pytest.param(config.USERNAME, "wrong-password", id="wrong-password"),
    pytest.param("no-such-user", config.PASSWORD, id="unknown-user"),
    pytest.param("no-such-user", "wrong-password", id="both-wrong"),
])
def test_invalid_credentials_are_rejected(login_page, username, password):
    login_page.login(username, password)
    assert login_page.error_message() == "Invalid credentials"
    assert "/auth/login" in login_page.driver.current_url  # still on login


def test_empty_fields_show_required_messages(login_page):
    login_page.submit()
    assert login_page.error_for("Username") == "Required"
    assert login_page.error_for("Password") == "Required"


def test_forgot_password_opens_reset_screen(login_page):
    login_page.open_forgot_password()
    login_page.wait_for_url("requestPasswordResetCode")
    assert login_page.reset_title() == "Reset Password"


@pytest.mark.smoke
def test_logout_returns_to_login(dashboard, login_page):
    dashboard.logout()
    login_page.wait_for_url("/auth/login")
    assert login_page.is_loaded()


def test_protected_page_requires_login(login_page):
    DashboardPage(login_page.driver).open()  # visit without signing in
    login_page.wait_for_url("/auth/login")
    assert login_page.is_loaded()
