import uuid

import pytest
from pydantic import ValidationError

from app.schemas.employee import EmployeeCreate, EmployeeUpdate


def employee_payload(email: str) -> dict[str, object]:
    return {
        "employee_code": "EMP-001",
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": email,
        "designation": "Engineer",
        "department_id": uuid.uuid4(),
    }


@pytest.mark.parametrize(
    "email",
    [
        "not-an-email",
        "missing-domain@",
        "missing-local@example.com",
        "two@@example.com",
        "name@.example.com",
        "name@example..com",
        "name@example.com\n",
    ],
)
def test_employee_create_rejects_malformed_email(email: str) -> None:
    with pytest.raises(ValidationError):
        EmployeeCreate(**employee_payload(email))


def test_employee_create_accepts_normal_email_address() -> None:
    employee = EmployeeCreate(**employee_payload("ada@example.com"))

    assert str(employee.email) == "ada@example.com"


def test_employee_update_rejects_malformed_email() -> None:
    with pytest.raises(ValidationError):
        EmployeeUpdate(email="invalid")
