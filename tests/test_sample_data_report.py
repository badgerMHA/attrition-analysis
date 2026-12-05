"""End-to-end check: load and clean the real sample file, then confirm the
headline figures in the report. Each expected value was counted by hand
from data/employees.csv (30 employees, 13 leavers)."""

from pathlib import Path

import pytest
from src.load_data import load_employee_data, clean_employee_data
from src.metrics import (
    attrition_rate,
    attrition_by_department,
    attrition_by_overtime,
    average_income_by_attrition,
    satisfaction_summary,
)

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "employees.csv"


@pytest.fixture
def employees():
    return clean_employee_data(load_employee_data(DATA_FILE))


def test_overall_attrition_rate(employees):
    assert len(employees) == 30
    assert attrition_rate(employees) == 43.33


def test_department_rates(employees):
    result = attrition_by_department(employees)
    rates = dict(zip(result["department"], result["attrition_rate"]))
    assert rates == {
        "Sales": 60.0,
        "Support": 60.0,
        "Operations": 40.0,
        "HR": 40.0,
        "IT": 40.0,
        "Finance": 20.0,
    }


def test_overtime_rates(employees):
    result = attrition_by_overtime(employees)
    assert result.to_dict("records") == [
        {"overtime": "No", "employees": 17, "leavers": 0, "attrition_rate": 0.0},
        {"overtime": "Yes", "employees": 13, "leavers": 13, "attrition_rate": 100.0},
    ]


def test_average_income(employees):
    result = average_income_by_attrition(employees)
    assert result.to_dict("records") == [
        {"attrition": "No", "avg_monthly_income": 6311.76},
        {"attrition": "Yes", "avg_monthly_income": 4415.38},
    ]


def test_satisfaction_rates(employees):
    result = satisfaction_summary(employees)
    assert result["attrition_rate"].tolist() == [100.0, 100.0, 0.0, 0.0]
