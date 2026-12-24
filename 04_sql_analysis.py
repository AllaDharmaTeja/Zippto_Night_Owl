
import os
import duckdb

SQL_FILE = "sql/business_questions.sql"
OUTPUT_DIR = "reports/sql_results"

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 65)
print("       ZIPPTO NIGHT OWL - SQL BUSINESS ANALYSIS")
print("=" * 65)

if not os.path.exists(SQL_FILE):
    raise FileNotFoundError(f"SQL file not found: {SQL_FILE}")

connection = duckdb.connect(database=":memory:")

with open(SQL_FILE, "r", encoding="utf-8") as file:
    sql_content = file.read()

statements = [
    statement.strip()
    for statement in sql_content.split(";")
    if statement.strip()
]

question_number = 0

try:
    for statement in statements:

        # Remove SQL comments before identifying the statement.
        lines = [
            line.strip()
            for line in statement.splitlines()
            if line.strip() and not line.strip().startswith("--")
        ]

        if not lines:
            continue

        sql_statement = "\n".join(lines)
        keyword = sql_statement.upper()

        # Execute views and other setup statements without counting them.
        if not keyword.startswith(("SELECT", "WITH")):
            connection.execute(sql_statement)
            continue

        question_number += 1

        print("\n" + "=" * 65)
        print(f"Q{question_number} - SQL RESULT")
        print("=" * 65)

        result_df = connection.execute(sql_statement).fetchdf()

        print(result_df.to_string(index=False))

        output_file = os.path.join(
            OUTPUT_DIR,
            f"sql_q{question_number:02d}.csv"
        )

        result_df.to_csv(output_file, index=False)

        print(f"\nSaved: {output_file}")

finally:
    connection.close()

print("\n" + "=" * 65)
print(f"SQL ANALYSIS COMPLETED: {question_number} questions executed")
print(f"Results folder: {OUTPUT_DIR}")
print("=" * 65)

if question_number != 12:
    raise ValueError(
        f"Expected 12 questions, but executed {question_number}."
    )
