"""Parent class holding the browser actions every page shares."""
import sys  # detect macOS for keyboard shortcuts

from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By  # locator strategies
from selenium.webdriver.common.keys import Keys  # keyboard keys
from selenium.webdriver.support import expected_conditions as EC  # ready-made wait conditions
from selenium.webdriver.support.ui import WebDriverWait  # explicit waits

from utils import config  # base URL and timeout


class BasePage:
    """Wraps Selenium with explicit waits. No implicit waits, no fixed sleeps."""

    PATH = ""  # each page overrides this with its URL path

    # Elements common to most OrangeHRM screens
    LOADER = (By.CSS_SELECTOR, ".oxd-form-loader, .oxd-loading-spinner")
    HEADER = (By.CSS_SELECTOR, ".oxd-topbar-header-breadcrumb h6")
    SUBMIT = (By.CSS_SELECTOR, "button[type='submit']")
    TOAST = (By.CSS_SELECTOR, ".oxd-toast")
    TABLE_ROWS = (By.CSS_SELECTOR, ".oxd-table-body .oxd-table-card")
    CONFIRM_DELETE = (By.XPATH, "//div[@role='document']//button[normalize-space()='Yes, Delete']")

    def __init__(self, driver):
        self.driver = driver  # active browser session
        # Retry automatically if Vue re-renders an element mid-check
        self.wait = WebDriverWait(driver, config.TIMEOUT,
                                  ignored_exceptions=[StaleElementReferenceException])

    # ---------- navigation ----------
    def open(self, path=None):
        """Load a URL path (default: this page's PATH) and wait until it is ready."""
        self.driver.get(f"{config.BASE_URL}/web/index.php{path or self.PATH}")
        self.wait_for_loader()
        return self  # allows LoginPage(driver).open().login(...)

    def wait_for_url(self, fragment):
        """Wait until the address contains the given text."""
        self.wait.until(EC.url_contains(fragment))

    def wait_for_loader(self):
        """Wait for the document to load and any spinner to disappear."""
        self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
        self.wait.until(EC.invisibility_of_element_located(self.LOADER))

    # ---------- element actions ----------
    def find(self, locator):
        """Return one element once it is visible."""
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        """Return all visible matches, waiting for at least one."""
        return self.wait.until(EC.visibility_of_all_elements_located(locator))

    def click(self, locator):
        """Click once the element is clickable and no spinner covers it."""
        self.wait_for_loader()
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        """Replace the content of an input with new text."""
        self.wait_for_loader()
        element = self.find(locator)
        # element.clear() does not notify Vue, so select all and delete instead
        modifier = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
        element.send_keys(modifier, "a")
        element.send_keys(Keys.DELETE)
        element.send_keys(text)

    def text_of(self, locator):
        """Visible text of an element."""
        return self.find(locator).text.strip()

    def texts_of(self, locator):
        """Visible text of every matching element."""
        return [element.text.strip() for element in self.find_all(locator)]

    def value_of(self, locator):
        """Current value of an input field."""
        return self.find(locator).get_attribute("value")

    def is_visible(self, locator):
        """True if the element appears within the timeout, otherwise False."""
        try:
            self.find(locator)
            return True
        except TimeoutException:
            return False

    # ---------- OrangeHRM widgets ----------
    @staticmethod
    def field_group(label):
        """XPath of the form block that has the given label."""
        return ("//div[contains(@class,'oxd-input-group')]"
                f"[.//label[normalize-space()='{label}']]")

    def input_for(self, label):
        """Locator of the text input under a label."""
        return By.XPATH, f"{self.field_group(label)}//input"

    def error_for(self, label):
        """Validation message shown under a labelled field."""
        error = (By.XPATH, f"{self.field_group(label)}"
                           "//span[contains(@class,'oxd-input-field-error-message')]")
        return self.text_of(error)

    def header_text(self):
        """Module name shown in the top bar."""
        return self.text_of(self.HEADER)

    def toast_text(self):
        """Wait for the pop-up notification and return its text."""
        return self.text_of(self.TOAST)

    def row_with_text(self, text):
        """Locator of the table row containing the text."""
        return (By.XPATH, "//div[contains(@class,'oxd-table-card')]"
                          f"[.//div[normalize-space()='{text}']]")

    def delete_row(self, text):
        """Click a row's trash icon and confirm the dialog."""
        row_xpath = self.row_with_text(text)[1]
        self.click((By.XPATH, f"{row_xpath}//button[.//i[contains(@class,'bi-trash')]]"))
        self.click(self.CONFIRM_DELETE)
