"""Dashboard screen, including the side menu and user menu."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class DashboardPage(BasePage):
    PATH = "/dashboard/index"

    # Locators
    WIDGET_TITLES = (By.CSS_SELECTOR, ".orangehrm-dashboard-widget-name p")
    MENU_ITEMS = (By.CSS_SELECTOR, ".oxd-main-menu-item span")
    MENU_SEARCH = (By.CSS_SELECTOR, ".oxd-main-menu-search input")
    USER_MENU = (By.CSS_SELECTOR, ".oxd-userdropdown-tab")
    USER_MENU_LINKS = (By.CSS_SELECTOR, ".oxd-dropdown-menu a")
    LOGOUT = (By.XPATH, "//a[normalize-space()='Logout']")

    def widget_titles(self):
        """Titles of the dashboard cards."""
        self.wait_for_loader()
        return self.texts_of(self.WIDGET_TITLES)

    def menu_items(self):
        """Names currently listed in the left menu."""
        return self.texts_of(self.MENU_ITEMS)

    def go_to(self, module):
        """Click a left-menu entry such as 'PIM' or 'Leave'."""
        self.click((By.XPATH, f"//a[contains(@class,'oxd-main-menu-item')][.//span[.='{module}']]"))
        self.wait_for_loader()

    def search_menu(self, text):
        """Filter the left menu and wait until every item matches."""
        self.type(self.MENU_SEARCH, text)
        self.wait.until(lambda d: all(
            text.lower() in item.text.lower() for item in d.find_elements(*self.MENU_ITEMS)))

    def open_user_menu(self):
        """Open the profile drop-down in the top-right corner."""
        self.click(self.USER_MENU)

    def user_menu_options(self):
        """Entries in the profile drop-down."""
        self.open_user_menu()
        return self.texts_of(self.USER_MENU_LINKS)

    def logout(self):
        """Sign out through the profile drop-down."""
        self.open_user_menu()
        self.click(self.LOGOUT)
