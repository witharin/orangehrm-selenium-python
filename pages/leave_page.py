"""Leave module: leave list, assign leave and leave types."""
from datetime import datetime  # format dates the way the app expects

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from pages.base_page import BasePage


class LeavePage(BasePage):
    PATH = "/leave/viewLeaveList"
    ASSIGN_PATH = "/leave/assignLeave"
    TYPES_PATH = "/leave/leaveTypeList"
    ADD_TYPE_PATH = "/leave/defineLeaveType"

    # Locators
    RESET = (By.XPATH, "//button[normalize-space()='Reset']")
    TOP_TABS = (By.CSS_SELECTOR, ".oxd-topbar-body-nav li")
    FIELD_ERRORS = (By.CSS_SELECTOR, ".oxd-input-field-error-message")

    def open_leave_list(self):
        """Open the leave list and wait for its default filters."""
        self.open()
        # Dates are filled in after the leave period loads
        self.wait.until(lambda d: self.value_of(self.input_for("From Date")) != "")
        return self

    def open_assign_leave(self):
        """Open the Assign Leave form."""
        return self.open(self.ASSIGN_PATH)

    def open_leave_types(self):
        """Open the list of leave types."""
        return self.open(self.TYPES_PATH)

    # ---------- leave list ----------
    def tabs(self):
        """Names in the Leave module's top navigation."""
        return self.texts_of(self.TOP_TABS)

    def from_date(self):
        """Value of the 'From Date' filter."""
        return self.value_of(self.input_for("From Date"))

    def date_format(self, label):
        """strftime pattern of a date field, read from its placeholder."""
        # The placeholder reveals the site setting, e.g. yyyy-mm-dd or yyyy-dd-mm
        text = self.find(self.input_for(label)).get_attribute("placeholder")
        return text.replace("yyyy", "%Y").replace("mm", "%m").replace("dd", "%d")

    def set_date(self, label, date):
        """Type a datetime into a date field using the site's configured format."""
        locator = self.input_for(label)
        self.type(locator, date.strftime(self.date_format(label)))
        self.find(locator).send_keys(Keys.TAB)  # close the calendar and validate

    def parse_date(self, label, text):
        """Convert a field's text back to a datetime."""
        return datetime.strptime(text, self.date_format(label))

    def reset(self):
        """Restore the default filters."""
        self.click(self.RESET)
        self.wait_for_loader()

    # ---------- assign leave ----------
    def submit_empty_assignment(self):
        """Press Assign with a blank form and return all error messages."""
        self.click(self.SUBMIT)
        return self.texts_of(self.FIELD_ERRORS)

    # ---------- leave types ----------
    def start_new_leave_type(self):
        self.open(self.ADD_TYPE_PATH)
        self.find(self.input_for("Name"))
        return self

    def save_leave_type(self, name):
        """Fill in the name and save."""
        self.type(self.input_for("Name"), name)
        self.click(self.SUBMIT)

    def add_leave_type(self, name):
        """Create a leave type and wait to land on the list."""
        self.start_new_leave_type()
        self.save_leave_type(name)
        self.wait_for_url("leaveTypeList")
        self.wait_for_loader()

    def has_leave_type(self, name):
        """True if the leave type appears in the list."""
        return self.is_visible(self.row_with_text(name))

    def delete_leave_type(self, name):
        """Delete a leave type and wait until its row is gone."""
        self.open_leave_types()
        self.delete_row(name)
        self.wait.until(lambda d: not d.find_elements(*self.row_with_text(name)))
