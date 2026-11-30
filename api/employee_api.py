"""Employee (PIM) endpoints."""


class EmployeeApi:
    """One method per employee operation. Methods return the HTTP response."""

    PATH = "/api/v2/pim/employees"

    def __init__(self, client):
        self.client = client  # an ApiClient

    def create(self, employee):
        """POST a new employee."""
        body = {
            "firstName": employee.first_name,
            "middleName": "",
            "lastName": employee.last_name,
            "employeeId": employee.employee_id,
        }
        return self.client.request("POST", self.PATH, json=body)

    def get(self, emp_number):
        """GET one employee by internal number (not the visible Employee Id)."""
        return self.client.request("GET", f"{self.PATH}/{emp_number}")

    def search(self, employee_id):
        """Return the list of employees matching an Employee Id."""
        response = self.client.request("GET", self.PATH, params={"employeeId": employee_id})
        response.raise_for_status()  # a failed search must not look like "no results"
        return response.json()["data"]

    def update(self, emp_number, employee):
        """PUT name and ID. PUT replaces values, so the ID must be sent again."""
        body = {
            "firstName": employee.first_name,
            "middleName": "",
            "lastName": employee.last_name,
            "employeeId": employee.employee_id,
        }
        return self.client.request(
            "PUT", f"{self.PATH}/{emp_number}/personal-details", json=body)

    def delete(self, *emp_numbers):
        """DELETE one or more employees."""
        return self.client.request("DELETE", self.PATH, json={"ids": list(emp_numbers)})
