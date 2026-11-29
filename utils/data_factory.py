"""Unique test data, so runs never collide on the shared demo site."""
import uuid  # random identifiers
from dataclasses import dataclass  # compact data class


@dataclass
class Employee:
    """The fields needed to create an employee."""
    first_name: str
    last_name: str
    employee_id: str


def unique_suffix(length=6):
    """Short random hex text, e.g. 'a3f9c1'."""
    return uuid.uuid4().hex[:length]


def new_employee():
    """Build an employee that does not exist yet."""
    suffix = unique_suffix()
    return Employee(
        first_name=f"Auto{suffix}",
        last_name="Tester",
        employee_id=str(uuid.uuid4().int)[:8],  # 8 digits (field allows 10)
    )
