"""Login screen."""
import logging  # report page reload attempts

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)  # pytest captures this in its reports


class LoginPage(BasePage):
    PATH = "/auth/login"
    LOAD_ATTEMPTS = 3  # slow servers sometimes never render the first request

    # Locators
    USERNAME = (By.NAME, "username")
    PASSWORD = (By.NAME, "password")
    ERROR_ALERT = (By.CSS_SELECTOR, ".oxd-alert-content-text")
    FORGOT_LINK = (By.CSS_SELECTOR, ".orangehrm-login-forgot-header")
    RESET_TITLE = (By.CSS_SELECTOR, ".orangehrm-forgot-password-title")

    def open(self, path=None):
        """Open the login page, reloading if the form does not appear."""
        for attempt in range(1, self.LOAD_ATTEMPTS + 1):
            try:
                super().open(path)  # load the URL
                self.find(self.USERNAME)  # the form is rendered by JavaScript
                return self
            except TimeoutException:
                if attempt == self.LOAD_ATTEMPTS:
                    raise  # still broken after every attempt: fail the test
                # Log the retry so a slow site is never hidden
                logger.warning("Login page did not load (attempt %s), reloading", attempt)

    def login(self, username, password):
        """Fill both fields and submit. Works for valid and invalid input."""
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.click(self.SUBMIT)

    def submit(self):
        """Press Login without typing anything."""
        self.click(self.SUBMIT)

    def error_message(self):
        """Banner text after a rejected login."""
        return self.text_of(self.ERROR_ALERT)

    def open_forgot_password(self):
        """Follow the 'Forgot your password?' link."""
        self.click(self.FORGOT_LINK)

    def reset_title(self):
        """Heading of the password reset screen."""
        return self.text_of(self.RESET_TITLE)

    def is_loaded(self):
        """True when the login form is on screen."""
        return self.is_visible(self.USERNAME)




# """Login screen."""
# from selenium.webdriver.common.by import By

# from pages.base_page import BasePage


# class LoginPage(BasePage):
#     PATH = "/auth/login"

#     # Locators
#     USERNAME = (By.NAME, "username")
#     PASSWORD = (By.NAME, "password")
#     ERROR_ALERT = (By.CSS_SELECTOR, ".oxd-alert-content-text")
#     FORGOT_LINK = (By.CSS_SELECTOR, ".orangehrm-login-forgot-header")
#     RESET_TITLE = (By.CSS_SELECTOR, ".orangehrm-forgot-password-title")

#     def open(self):
#         """Open the login page and wait for the form (rendered by JavaScript)."""
#         super().open()
#         self.find(self.USERNAME)
#         return self

#     def login(self, username, password):
#         """Fill both fields and submit. Works for valid and invalid input."""
#         self.type(self.USERNAME, username)
#         self.type(self.PASSWORD, password)
#         self.click(self.SUBMIT)

#     def submit(self):
#         """Press Login without typing anything."""
#         self.click(self.SUBMIT)

#     def error_message(self):
#         """Banner text after a rejected login."""
#         return self.text_of(self.ERROR_ALERT)

#     def open_forgot_password(self):
#         """Follow the 'Forgot your password?' link."""
#         self.click(self.FORGOT_LINK)

#     def reset_title(self):
#         """Heading of the password reset screen."""
#         return self.text_of(self.RESET_TITLE)

#     def is_loaded(self):
#         """True when the login form is on screen."""
#         return self.is_visible(self.USERNAME)
