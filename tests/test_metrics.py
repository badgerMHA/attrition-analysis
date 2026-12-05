import pandas as pd
from src.metrics import (
    attrition_rate,
    attrition_by_department,
    attrition_by_overtime,
    average_income_by_attrition,
    satisfaction_summary,
)


def make_employees():
    """Six made-up employees with results that are easy to check by hand.

    id  department  overtime  satisfaction  income  left?
    1   Sales       Yes       1             3000    Yes
    2   Sales       Yes       2             4000    Yes
    3   Sales       No        2             5000    No
    4   HR          Yes       3             3500    Yes
    5   HR          No        4             6000    No
    6   IT          No        4             7000    No
    """
    return pd.DataFrame(
        {
            "employee_id": [1, 2, 3, 4, 5, 6],
            "department": ["Sales", "Sales", "Sales", "HR", "HR", "IT"],
            "overtime": ["Yes", "Yes", "No", "Yes", "No", "No"],
            "job_satisfaction": [1, 2, 2, 3, 4, 4],
            "monthly_income": [3000, 4000, 5000, 3500, 6000, 7000],
            "attrition": ["Yes", "Yes", "No", "Yes", "No", "No"],
        }
    )


# ---------- attrition_rate ----------

def test_attrition_rate_returns_expected_percent():
    # 3 of 6 employees left.
    assert attrition_rate(make_employees()) == 50.0


def test_attrition_rate_when_nobody_left():
    df = pd.DataFrame({"employee_id": [1, 2], "attrition": ["No", "No"]})
    assert attrition_rate(df) == 0.0


def test_attrition_rate_when_everybody_left():
    df = pd.DataFrame({"employee_id": [1, 2], "attrition": ["Yes", "Yes"]})
    assert attrition_rate(df) == 100.0


def test_attrition_rate_is_rounded_to_two_decimals():
    # 1 of 3 left = 33.333...%
    df = pd.DataFrame({"employee_id": [1, 2, 3], "attrition": ["Yes", "No", "No"]})
    assert attrition_rate(df) == 33.33


# ---------- attrition_by_department ----------

def test_attrition_by_department_returns_expected_columns():
    result = attrition_by_department(make_employees())
    assert list(result.columns) == ["department", "employees", "leavers", "attrition_rate"]


def test_attrition_by_department_values_sorted_highest_rate_first():
    result = attrition_by_department(make_employees())
    assert result.to_dict("records") == [
        {"department": "Sales", "employees": 3, "leavers": 2, "attrition_rate": 66.67},
        {"department": "HR", "employees": 2, "leavers": 1, "attrition_rate": 50.0},
        {"department": "IT", "employees": 1, "leavers": 0, "attrition_rate": 0.0},
    ]


# ---------- attrition_by_overtime ----------

def test_attrition_by_overtime_values():
    result = attrition_by_overtime(make_employees())
    assert list(result.columns) == ["overtime", "employees", "leavers", "attrition_rate"]
    assert result.to_dict("records") == [
        {"overtime": "No", "employees": 3, "leavers": 0, "attrition_rate": 0.0},
        {"overtime": "Yes", "employees": 3, "leavers": 3, "attrition_rate": 100.0},
    ]


# ---------- average_income_by_attrition ----------

def test_average_income_by_attrition_values():
    # Stayers: (5000 + 6000 + 7000) / 3 = 6000. Leavers: (3000 + 4000 + 3500) / 3 = 3500.
    result = average_income_by_attrition(make_employees())
    assert result.to_dict("records") == [
        {"attrition": "No", "avg_monthly_income": 6000.0},
        {"attrition": "Yes", "avg_monthly_income": 3500.0},
    ]


def test_average_income_is_rounded_to_two_decimals():
    # (1000 + 1000 + 1001) / 3 = 1000.333...
    df = pd.DataFrame(
        {"employee_id": [1, 2, 3], "monthly_income": [1000, 1000, 1001], "attrition": ["Yes", "Yes", "Yes"]}
    )
    result = average_income_by_attrition(df)
    assert result["avg_monthly_income"].tolist() == [1000.33]


# ---------- satisfaction_summary ----------

def test_satisfaction_summary_rate_is_share_of_each_group_that_left():
    # Score 1: 1 of 2 left (50%). Score 2: 2 of 2 left (100%). Score 4: 0 of 1 left (0%).
    df = pd.DataFrame(
        {
            "employee_id": [1, 2, 3, 4, 5],
            "job_satisfaction": [1, 1, 2, 2, 4],
            "attrition": ["Yes", "No", "Yes", "Yes", "No"],
        }
    )
    result = satisfaction_summary(df)
    assert result["attrition_rate"].tolist() == [50.0, 100.0, 0.0]


def test_satisfaction_summary_values_sorted_by_score():
    result = satisfaction_summary(make_employees())
    assert result.to_dict("records") == [
        {"job_satisfaction": 1, "total_employees": 1, "leavers": 1, "attrition_rate": 100.0},
        {"job_satisfaction": 2, "total_employees": 2, "leavers": 1, "attrition_rate": 50.0},
        {"job_satisfaction": 3, "total_employees": 1, "leavers": 1, "attrition_rate": 100.0},
        {"job_satisfaction": 4, "total_employees": 2, "leavers": 0, "attrition_rate": 0.0},
    ]


# ---------- all breakdowns agree with the overall totals ----------

def test_breakdowns_add_up_to_the_whole_workforce():
    df = make_employees()
    total_leavers = (df["attrition"] == "Yes").sum()
    for table, count_column in [
        (attrition_by_department(df), "employees"),
        (attrition_by_overtime(df), "employees"),
        (satisfaction_summary(df), "total_employees"),
    ]:
        assert table[count_column].sum() == len(df)
        assert table["leavers"].sum() == total_leavers
