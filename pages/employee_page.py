"""PIM module: employee list, add employee and personal details."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class EmployeePage(BasePage):
    PATH = "/pim/viewEmployeeList"
    ADD_PATH = "/pim/addEmployee"

    # Locators
    FIRST_NAME = (By.NAME, "firstName")
    LAST_NAME = (By.NAME, "lastName")
    FIRST_NAME_ERROR = (By.XPATH, "//input[@name='firstName']/../following-sibling::span")
    LAST_NAME_ERROR = (By.XPATH, "//input[@name='lastName']/../following-sibling::span")
    CANCEL = (By.XPATH, "//button[normalize-space()='Cancel']")
    RESET = (By.XPATH, "//button[normalize-space()='Reset']")
    DETAILS_NAME = (By.CSS_SELECTOR, ".orangehrm-edit-employee-name h6")
    NO_RECORDS = (By.XPATH, "//span[normalize-space()='No Records Found']")

    # ---------- add employee ----------
    def open_add_form(self):
        """Open the Add Employee form."""
        self.open(self.ADD_PATH)
        self.find(self.FIRST_NAME)
        # The app pre-fills the ID asynchronously; wait so it cannot overwrite our typing
        self.wait.until(lambda d: self.value_of(self.input_for("Employee Id")) != "")
        return self

    def fill_employee(self, employee):
        """Type the name and ID into the Add Employee form."""
        self.type(self.FIRST_NAME, employee.first_name)
        self.type(self.LAST_NAME, employee.last_name)
        self.type(self.input_for("Employee Id"), employee.employee_id)

    def add_employee(self, employee):
        """Create an employee and wait for the details page."""
        self.open_add_form()
        self.fill_employee(employee)
        self.click(self.SUBMIT)
        self.wait_for_url("viewPersonalDetails")
        # Wait until the saved name has loaded into the header
        self.wait.until(lambda d: employee.first_name in self.text_of(self.DETAILS_NAME))

    def save(self):
        """Press Save on the current form."""
        self.click(self.SUBMIT)

    def cancel(self):
        """Leave the form without saving."""
        self.click(self.CANCEL)
        self.wait_for_url("viewEmployeeList")

    def name_errors(self):
        """Validation messages for first and last name."""
        return self.text_of(self.FIRST_NAME_ERROR), self.text_of(self.LAST_NAME_ERROR)

    # ---------- edit ----------
    def update_last_name(self, last_name):
        """Change the last name on the personal details page."""
        self.type(self.LAST_NAME, last_name)
        # The page has several Save buttons; the first belongs to personal details
        self.click(self.SUBMIT)

    # ---------- search ----------
    def search_by_id(self, employee_id):
        """Search by ID and wait until the table shows the result of that search."""
        self.type(self.input_for("Employee Id"), employee_id)
        self.click(self.SUBMIT)

        def results_ready(driver):
            rows = driver.find_elements(*self.TABLE_ROWS)
            if rows:  # every visible row must match the ID
                return all(employee_id in row.text for row in rows)
            return bool(driver.find_elements(*self.NO_RECORDS))  # or an empty result

        self.wait.until(results_ready)

    def result_rows(self):
        """Text of each row currently in the table."""
        return [row.text for row in self.driver.find_elements(*self.TABLE_ROWS)]

    def reset_search(self):
        """Clear the search filters."""
        self.click(self.RESET)
        self.wait_for_loader()

    def search_id_value(self):
        """Current content of the Employee Id filter."""
        return self.value_of(self.input_for("Employee Id"))

    def delete_employee(self, employee_id):
        """Delete one employee from the filtered list."""
        self.open()
        self.search_by_id(employee_id)
        self.delete_row(employee_id)
