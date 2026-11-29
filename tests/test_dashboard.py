"""Dashboard content and navigation."""
import pytest

pytestmark = pytest.mark.dashboard


@pytest.mark.smoke
def test_dashboard_shows_core_widgets(dashboard):
    titles = dashboard.widget_titles()
    for expected in ("Time at Work", "My Actions", "Quick Launch"):
        assert expected in titles


def test_side_menu_lists_main_modules(dashboard):
    items = dashboard.menu_items()
    for module in ("Admin", "PIM", "Leave", "Dashboard"):
        assert module in items


@pytest.mark.parametrize("module", ["PIM", "Leave", "Directory"])
def test_side_menu_navigates_to_module(dashboard, module):
    dashboard.go_to(module)
    # The header can briefly show the old page, so wait for the new name
    dashboard.wait.until(lambda d: dashboard.header_text() == module)
    assert dashboard.header_text() == module


def test_menu_search_filters_items(dashboard):
    dashboard.search_menu("Lea")
    assert dashboard.menu_items() == ["Leave"]


def test_user_menu_offers_account_actions(dashboard):
    options = dashboard.user_menu_options()
    for expected in ("About", "Support", "Change Password", "Logout"):
        assert expected in options
