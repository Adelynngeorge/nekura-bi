
# importing the libraries needed for sql security testing
import os
import sqlite3
import pytest
import pandas as pd
import sqlglot

from sqlglot import exp


# using a temporary api key so testing does not require gemini
os.environ.setdefault("GEMINI_API_KEY", "test-key")


# importing the copilot security functions
from src.copilot import validate_sql, execute_sql


# checking if a normal select query is allowed
def test_valid_select_query():

    sql = "SELECT * FROM sales LIMIT 5"

    result = validate_sql(sql)

    assert result is not None


# checking if aggregate queries are allowed
def test_valid_aggregate_query():

    sql = "SELECT SUM(price) FROM sales"

    result = validate_sql(sql)

    assert result is not None


# checking if group by queries are allowed
def test_valid_group_by_query():

    sql = """
    SELECT customer_state, SUM(price)
    FROM sales
    GROUP BY customer_state
    """

    result = validate_sql(sql)

    assert result is not None


# checking if delete commands are blocked
def test_delete_query_blocked():

    with pytest.raises(ValueError):

        validate_sql("DELETE FROM sales")


# checking if drop table commands are blocked
def test_drop_table_blocked():

    with pytest.raises(ValueError):

        validate_sql("DROP TABLE sales")


# checking if update commands are blocked
def test_update_query_blocked():

    with pytest.raises(ValueError):

        validate_sql(
            "UPDATE sales SET price = 0"
        )


# checking if insert commands are blocked
def test_insert_query_blocked():

    with pytest.raises(ValueError):

        validate_sql(
            "INSERT INTO sales (price) VALUES (100)"
        )


# checking if create table commands are blocked
def test_create_table_blocked():

    with pytest.raises(ValueError):

        validate_sql(
            "CREATE TABLE unauthorized (id INTEGER)"
        )


# checking if alter table commands are blocked
def test_alter_table_blocked():

    with pytest.raises(ValueError):

        validate_sql(
            "ALTER TABLE sales ADD COLUMN test TEXT"
        )


# checking if multiple sql statements are blocked
def test_multiple_queries_blocked():

    with pytest.raises(ValueError):

        validate_sql(
            "SELECT * FROM sales; DROP TABLE sales;"
        )


# checking if unauthorized tables are blocked
def test_unauthorized_table_blocked():

    with pytest.raises(ValueError):

        validate_sql(
            "SELECT * FROM sqlite_master"
        )


# checking if unknown tables are blocked
def test_unknown_table_blocked():

    with pytest.raises(ValueError):

        validate_sql(
            "SELECT * FROM unauthorized_table"
        )


# checking if a missing limit is automatically added
def test_automatic_query_limit():

    result = validate_sql(
        "SELECT * FROM sales"
    )

    parsed = sqlglot.parse_one(
        result,
        read="sqlite"
    )

    assert int(
        parsed.args["limit"].expression.this
    ) == 100


# checking if an existing limit is preserved
def test_existing_limit_preserved():

    result = validate_sql(
        "SELECT * FROM sales LIMIT 5"
    )

    parsed = sqlglot.parse_one(
        result,
        read="sqlite"
    )

    assert int(
        parsed.args["limit"].expression.this
    ) == 5


# checking if excessive query limits are reduced
def test_excessive_limit_reduced():

    result = validate_sql(
        "SELECT * FROM sales LIMIT 100000"
    )

    parsed = sqlglot.parse_one(
        result,
        read="sqlite"
    )

    assert int(
        parsed.args["limit"].expression.this
    ) == 100


# checking if valid common table expressions are allowed
def test_valid_cte_query():

    sql = """
    WITH revenue_summary AS (
        SELECT customer_state, SUM(price) AS revenue
        FROM sales
        GROUP BY customer_state
    )
    SELECT * FROM revenue_summary
    """

    result = validate_sql(sql)

    assert result is not None


# checking if unauthorized tables inside ctes are blocked
def test_unauthorized_cte_blocked():

    sql = """
    WITH unauthorized AS (
        SELECT * FROM sqlite_master
    )
    SELECT * FROM unauthorized
    """

    with pytest.raises(ValueError):

        validate_sql(sql)


# checking if a safe query returns a dataframe
def test_safe_query_execution():

    results = execute_sql(
        "SELECT price FROM sales LIMIT 5"
    )

    assert isinstance(results, pd.DataFrame)

    assert len(results) == 5


# checking if the execution function enforces the row limit
def test_execution_row_limit():

    results = execute_sql(
        "SELECT price FROM sales"
    )

    assert len(results) <= 100


# checking if the execution function blocks unsafe queries
def test_unsafe_query_execution():

    with pytest.raises(ValueError):

        execute_sql("DELETE FROM sales")


# checking if dangerous database functions are blocked
def test_dangerous_function_blocked():

    with pytest.raises(
        (ValueError, sqlite3.DatabaseError, pd.errors.DatabaseError)
    ):

        execute_sql(
            "SELECT load_extension('unauthorized') FROM sales LIMIT 1"
        )
