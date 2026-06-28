from query_assistant.artifacts.sql_safety import (
    ensure_limit,
    extract_cte_names,
    extract_table_refs,
    has_disallowed_prefix,
    normalize_table_name,
    sql_safety_reason,
)


SCHEMA = {"orders": ["order_id"], "order_items": ["order_id"]}


def test_extract_helpers_normalize_sql_references():
    sql = "WITH totals AS (SELECT * FROM orders) SELECT * FROM totals JOIN order_items oi ON 1=1"

    assert extract_table_refs(sql) == ["orders", "totals", "order_items"]
    assert extract_cte_names(sql) == ["totals"]
    assert normalize_table_name("analytics.orders") == "orders"
    assert has_disallowed_prefix("information_schema.tables")


def test_sql_safety_allows_known_selects_and_ctes():
    assert sql_safety_reason("SELECT * FROM orders", SCHEMA) == ""
    assert sql_safety_reason("WITH totals AS (SELECT * FROM orders) SELECT * FROM totals", SCHEMA) == ""


def test_sql_safety_blocks_dangerous_or_unknown_queries():
    assert sql_safety_reason("DELETE FROM orders", SCHEMA) == "Only SELECT statements are allowed."
    assert sql_safety_reason("SELECT * FROM unknown_table", SCHEMA) == "Unknown table referenced: unknown_table"
    assert sql_safety_reason("SELECT * FROM information_schema.tables", SCHEMA) == (
        "The query references a system schema that is blocked."
    )
    assert sql_safety_reason("SELECT * FROM orders; DROP TABLE orders", SCHEMA) == (
        "The query includes a disallowed keyword or construct."
    )


def test_ensure_limit_adds_or_skips_limit_as_needed():
    assert ensure_limit("SELECT * FROM orders", limit=20) == "SELECT * FROM orders LIMIT 20"
    assert ensure_limit("SELECT COUNT(*) FROM orders", limit=20) == "SELECT COUNT(*) FROM orders"
    assert ensure_limit("SELECT * FROM orders LIMIT 5", limit=20) == "SELECT * FROM orders LIMIT 5"
    assert ensure_limit("SELECT * FROM orders", limit=0) == "SELECT * FROM orders"


def test_ensure_limit_chart_mode_adds_ordering():
    assert ensure_limit("SELECT month, revenue FROM orders", limit=200, chart_mode=True) == (
        "SELECT month, revenue FROM orders ORDER BY 1"
    )
    assert ensure_limit("SELECT month, revenue FROM orders LIMIT 10", limit=200, chart_mode=True) == (
        "SELECT month, revenue FROM orders  ORDER BY 1 LIMIT 10"
    )
