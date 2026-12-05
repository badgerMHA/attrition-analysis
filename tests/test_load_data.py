import pandas as pd
import pytest
from src.load_data import clean_employee_data


def make_raw_employees():
    """Three employees in the raw CSV layout, with messy and missing values."""
    return pd.DataFrame(
        {
            "employee_id": [1, 2, 3],
            "department": [" Sales ", None, "HR"],
            "age": [30, 40, 50],
            "monthly_income": [1000, None, 3000],
            "job_satisfaction": [1, None, 4],
            "overtime": [" Yes", None, "No"],
            "travel_frequency": ["Frequent ", None, "Rarely"],
            "years_at_company": [1, 2, 3],
            "attrition": [" yes", "NO", "No"],
        }
    )


def test_missing_required_column_raises_clear_error():
    raw = make_raw_employees().drop(columns=["overtime"])
    with pytest.raises(ValueError, match="overtime"):
        clean_employee_data(raw)


def test_text_values_are_trimmed_and_attrition_is_standardised():
    cleaned = clean_employee_data(make_raw_employees())
    assert cleaned.loc[0, "department"] == "Sales"
    assert cleaned.loc[0, "overtime"] == "Yes"
    assert cleaned.loc[0, "travel_frequency"] == "Frequent"
    assert cleaned["attrition"].tolist() == ["Yes", "No", "No"]


def test_missing_values_get_documented_defaults():
    cleaned = clean_employee_data(make_raw_employees())
    row = cleaned.loc[1]
    assert row["department"] == "Unknown"
    assert row["overtime"] == "No"
    assert row["travel_frequency"] == "Rarely"
    assert row["job_satisfaction"] == 3
    # Median of the known incomes (1000 and 3000).
    assert row["monthly_income"] == 2000


def test_cleaning_does_not_change_the_original_data():
    raw = make_raw_employees()
    before = raw.copy()
    clean_employee_data(raw)
    pd.testing.assert_frame_equal(raw, before)
