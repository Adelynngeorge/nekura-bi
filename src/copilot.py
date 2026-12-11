import os
import sqlite3
import pandas as pd
import sqlglot

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from sqlglot import exp
from contextlib import closing


# 1. config project paths and load environment variables

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "business_intelligence.db"

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key is missing.")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


#database connection

def connect_database():

    return sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )


#retrieve database schema for the sales table

def get_schema():

    with closing(connect_database()) as conn:

        schema = pd.read_sql_query(
            "PRAGMA table_info(sales)",
            conn
        )

    return schema[["name", "type"]].to_string(
        index=False
    )


#generate SQL query using Gemini AI

def generate_sql(question):

    schema = get_schema()

    prompt = f"""
    You are an expert business intelligence analyst
    specializing in SQLite and business analytics.

    Generate a single SQLite SELECT query.

    Database table: sales

    Database schema:
    {schema}

    Business rules:

    1. Return SQL only, without explanations.
    2. Use only the sales table.
    3. Use actual column names from the schema.
    4. Each row represents one order item.
    5. Count distinct order_id for order counts.
    6. Count distinct customer_unique_id for customers.
    7. Use price_usd for merchandise revenue if available.
    8. Otherwise multiply price by 0.20 for USD.
    9. Use freight_value_usd for shipping if available.
    10. Otherwise multiply freight_value by 0.20.
    11. Use merchandise revenue divided by distinct
        order counts for average order value.
    12. Aggregate delivery metrics at order level.
    13. Round monetary results to two decimal places.
    14. Respect the number of results requested.
    15. Return no more than 100 rows.
    16. Never modify or delete database records.
    17. Reject requests to modify the database.

    Business question:
    {question}
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    sql = response.text.strip()

    sql = sql.replace("```sql", "")
    sql = sql.replace("```", "").strip()

    return sql


#sql validation function to ensure safety and correctness

def validate_sql(sql):

    statements = sqlglot.parse(
        sql,
        read="sqlite"
    )

    if len(statements) != 1:
        raise ValueError(
            "Only one SQL query is allowed."
        )

    parsed = statements[0]

    if not isinstance(parsed, exp.Select):
        raise ValueError(
            "Only SELECT queries are allowed."
        )

    forbidden = (
        exp.Delete,
        exp.Update,
        exp.Insert,
        exp.Drop,
        exp.Create,
        exp.Alter,
        exp.Command
    )

    for node in parsed.walk():

        if isinstance(node, forbidden):

            raise ValueError(
                "Unsafe SQL operation detected."
            )

    # Allow common table expressions

    cte_names = {
        cte.alias_or_name.lower()
        for cte in parsed.find_all(exp.CTE)
    }

    # Prevent access to unauthorized tables

    for table in parsed.find_all(exp.Table):

        if table.name.lower() not in (
            {"sales"} | cte_names
        ):

            raise ValueError(
                "Unauthorized table detected."
            )

    # Preserve the requested number of results

    limit = parsed.args.get("limit")

    if limit is None:

        parsed = parsed.limit(100)

    else:

        value = limit.expression

        if (
            not isinstance(value, exp.Literal)
            or not value.is_int
        ):

            raise ValueError(
                "Invalid query limit."
            )

        if not 0 <= int(value.this) <= 100:

            parsed = parsed.limit(100)

    return parsed.sql(dialect="sqlite")


#sql execution function to run validated queries against the database
def execute_sql(sql):

    safe_sql = validate_sql(sql)

    with closing(connect_database()) as conn:

        # Prevent database modifications

        conn.execute("PRAGMA query_only = ON")

        # Restrict database access at execution time

        def authorize(action, arg1, arg2, db, source):

            if action == sqlite3.SQLITE_READ:
                if arg1.lower() != "sales":
                    return sqlite3.SQLITE_DENY

            elif action == sqlite3.SQLITE_FUNCTION:
                if (arg2 or "").lower() in {
                    "load_extension",
                    "readfile",
                    "writefile"
                }:
                    return sqlite3.SQLITE_DENY

            elif action not in {
                sqlite3.SQLITE_SELECT,
                sqlite3.SQLITE_RECURSIVE
            }:
                return sqlite3.SQLITE_DENY

            return sqlite3.SQLITE_OK

        conn.set_authorizer(authorize)

        # Stop excessively expensive queries

        remaining = 20000

        def progress_handler():

            nonlocal remaining

            remaining -= 1

            return int(remaining <= 0)

        conn.set_progress_handler(
            progress_handler,
            1000
        )

        results = pd.read_sql_query(
            safe_sql,
            conn
        )

    return results


# AI business intelligence copilot function to handle user questions and return results

def ask_copilot(question):

    if not question.strip():

        raise ValueError(
            "Please enter a business question."
        )

    # Generate SQL using Gemini

    sql = generate_sql(question)

    # Validate the generated query

    safe_sql = validate_sql(sql)

    # Execute the validated query

    results = execute_sql(safe_sql)

    return safe_sql, results


#interactive application entry point for the AI business intelligence copilot

if __name__ == "__main__":

    print("\nAI BUSINESS INTELLIGENCE COPILOT")

    print("=" * 60)

    print("Powered by Gemini AI and SQLite")

    print("Currency: USD (assumed rate: 0.20 USD per BRL)")

    print("Type 'exit' to end the session.")

    print("=" * 60)

    while True:

        question = input(
            "\nAsk a business question: "
        )

        if question.lower().strip() == "exit":

            print("\nCopilot session ended.")

            break

        if not question.strip():

            continue

        try:

            sql, results = ask_copilot(question)

            print("\nGENERATED SQL")

            print("=" * 60)

            print(sql)

            print("\nBUSINESS RESULTS")

            print("=" * 60)

            if results.empty:

                print("No matching records found.")

            else:

                print(
                    results.to_string(index=False)
                )

                print(
                    f"\nTotal rows returned: {len(results)}"
                )

        except Exception as error:

            print(f"\nError: {error}")