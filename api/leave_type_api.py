"""Leave type endpoints."""


class LeaveTypeApi:
    PATH = "/api/v2/leave/leave-types"

    def __init__(self, client):
        self.client = client  # an ApiClient

    def create(self, name):
        """POST a new leave type."""
        body = {"name": name, "situational": False}
        return self.client.request("POST", self.PATH, json=body)

    def find_by_name(self, name):
        """Return the active leave type with this name, or None."""
        # limit=0 returns every record instead of the first page
        response = self.client.request("GET", self.PATH, params={"limit": 0})
        response.raise_for_status()
        return next((item for item in response.json()["data"] if item["name"] == name), None)

    def delete(self, *ids):
        """DELETE one or more leave types."""
        return self.client.request("DELETE", self.PATH, json={"ids": list(ids)})
