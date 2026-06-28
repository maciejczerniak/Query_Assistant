from datetime import date, datetime
from decimal import Decimal

from query_assistant.artifacts.llm_utils import (
    clean_sql,
    clean_text,
    generate_answer,
    infer_range_answer,
    make_json_safe,
    strip_code_fences,
)


def test_clean_text_removes_model_thinking_tags():
    assert clean_text("<think>hidden</think>\nSELECT 1") == "SELECT 1"


def test_strip_code_fences_and_clean_sql_normalize_model_output():
    assert strip_code_fences("```sql\nSELECT * FROM orders;\n```") == "SELECT * FROM orders;"
    assert clean_sql("SQL: SELECT * FROM orders;") == "SELECT * FROM orders"
    assert clean_sql("```sql\nSELECT 1;\n```") == "SELECT 1"


def test_make_json_safe_converts_common_database_types():
    payload = {
        "created": datetime(2025, 1, 2, 3, 4, 5),
        "day": date(2025, 1, 2),
        "amount": Decimal("12.50"),
        "blob": b"abc",
        "items": (Decimal("1.5"),),
    }

    assert make_json_safe(payload) == {
        "created": "2025-01-02T03:04:05",
        "day": "2025-01-02",
        "amount": 12.5,
        "blob": "abc",
        "items": [1.5],
    }


def test_generate_answer_is_deterministic():
    assert generate_answer("question", [{"count": 1}], model=None) == "Here are the results."
    assert generate_answer("question", [], model=None) == "No data was found."


def test_infer_range_answer_for_single_row_min_max():
    answer = infer_range_answer([{"earliest_date": date(2024, 1, 1), "latest_date": date(2024, 12, 31)}])

    assert answer == (
        "The range is from 2024-01-01 to 2024-12-31. "
        "These are the earliest and latest dates in the data."
    )
    assert infer_range_answer([]) is None
    assert infer_range_answer([{"min": 1}, {"max": 2}]) is None
