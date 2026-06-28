import query_assistant.artifacts.chat_utils as chat_utils
from query_assistant.artifacts.chat_utils import (
    get_db_display_name,
    get_last_result,
    is_followup_plot_request,
    needs_clarification,
    parse_chart_intent,
    query_with_retries,
)


def test_parse_chart_intent_detects_chart_type_and_grain():
    intent = parse_chart_intent("Plot monthly revenue as a line chart", False)

    assert intent["requested"] is True
    assert intent["chart_type"] == "line"
    assert intent["grain"] == "month"


def test_parse_chart_intent_respects_toggle_without_keywords():
    intent = parse_chart_intent("Top categories by revenue", True)

    assert intent["requested"] is True
    assert intent["chart_type"] == "auto"
    assert intent["grain"] == "auto"


def test_needs_clarification_for_generic_question():
    schema = {"orders": ["order_id", "order_date"], "customers": ["customer_id"]}

    assert needs_clarification("show me data", schema) == (
        "Could you clarify what you want to see? "
        "For example, ask about customers, orders, or specify a metric and time range."
    )


def test_needs_clarification_allows_specific_schema_question():
    schema = {"orders": ["order_id", "order_date", "total_amount"]}

    assert needs_clarification("show total_amount from orders", schema) is None


def test_followup_plot_request_requires_plot_and_reference_words():
    assert is_followup_plot_request("plot those results")
    assert not is_followup_plot_request("plot monthly sales")
    assert not is_followup_plot_request("show those results")


def test_get_last_result_returns_latest_assistant_rows():
    messages = [
        {"role": "assistant", "rows": [{"older": 1}]},
        {"role": "user", "content": "another question"},
        {"role": "assistant", "rows": [{"newer": 2}], "sql": "SELECT 1"},
    ]

    assert get_last_result(messages) == messages[-1]


def test_get_db_display_name_from_url(monkeypatch):
    monkeypatch.delenv("DB_NAME", raising=False)

    assert get_db_display_name("mysql+pymysql://user:pass@host:3306/analytics") == "analytics"
    assert get_db_display_name("sqlite:///demo.sqlite") == "demo.sqlite"


def test_query_with_retries_returns_rows_on_success(monkeypatch):
    monkeypatch.setattr(chat_utils, "to_sql_query", lambda *args, **kwargs: "SELECT * FROM orders")
    monkeypatch.setattr(chat_utils, "run_query", lambda db_url, sql: [{"order_id": 1}])

    result = query_with_retries(
        "show orders",
        "orders: order_id INT",
        {"orders": ["order_id"]},
        "sqlite:///demo.sqlite",
        model=None,
        max_retries=0,
    )

    assert result == {"sql": "SELECT * FROM orders", "rows": [{"order_id": 1}], "error": None}


def test_query_with_retries_repairs_failed_sql(monkeypatch):
    attempts = []

    monkeypatch.setattr(chat_utils, "to_sql_query", lambda *args, **kwargs: "SELECT * FROM orders")
    monkeypatch.setattr(chat_utils, "fix_sql_query", lambda *args, **kwargs: "SELECT order_id FROM orders")

    def fake_run_query(db_url, sql):
        attempts.append(sql)
        if len(attempts) == 1:
            raise RuntimeError("bad column")
        return [{"order_id": 1}]

    monkeypatch.setattr(chat_utils, "run_query", fake_run_query)

    result = query_with_retries(
        "show orders",
        "orders: order_id INT",
        {"orders": ["order_id"]},
        "sqlite:///demo.sqlite",
        model=None,
        max_retries=1,
    )

    assert attempts == ["SELECT * FROM orders", "SELECT order_id FROM orders"]
    assert result["rows"] == [{"order_id": 1}]
    assert result["error"] is None


def test_query_with_retries_returns_safety_error(monkeypatch):
    monkeypatch.setattr(chat_utils, "to_sql_query", lambda *args, **kwargs: "DROP TABLE orders")

    result = query_with_retries(
        "drop orders",
        "orders: order_id INT",
        {"orders": ["order_id"]},
        "sqlite:///demo.sqlite",
        model=None,
        max_retries=0,
    )

    assert result == {"sql": "DROP TABLE orders", "rows": None, "error": "Only SELECT statements are allowed."}
