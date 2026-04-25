import os
import psycopg2
import psycopg2.extras


def run_query(query: str, params: tuple = ()) -> list:
    """
    Runs a SQL query against the PostgreSQL database and returns the results.

    Args:
        query: The SQL query to run. Use %s as placeholders for values (prevents SQL injection).
        params: The values to fill into the %s placeholders.

    Returns:
        A list of dictionaries, where each dictionary is a row from the database.
        Returns an empty list if the query has no results (e.g. INSERT, UPDATE).
    """

    # Connect to the database using values from the .env file
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "technical_assessment"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD")  # No fallback — will crash if missing, which is intentional
    )

    # RealDictCursor makes each row come back as a dictionary like {"title": "Solar Energy"}
    # instead of a plain tuple like ("Solar Energy",)
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cursor.execute(query, params)

    # Commit is needed for INSERT/UPDATE/DELETE to actually save to the database
    conn.commit()

    # cursor.description is None when the query returns no rows (e.g. INSERT)
    if cursor.description:
        rows = []
        for row in cursor.fetchall():
            rows.append(dict(row))
    else:
        rows = []

    cursor.close()
    conn.close()

    return rows
