import os
import psycopg2
import psycopg2.extras
from typing import Any


def run_query(query: str, params: tuple = ()) -> list:
	conn = psycopg2.connect(
		host=os.getenv("DB_HOST", "localhost"),
		port=os.getenv("DB_PORT", "5432"),
		dbname=os.getenv("DB_NAME", "technical_assessment"),
		user=os.getenv("DB_USER", "postgres"),
		password=os.getenv("DB_PASSWORD")
	)

	cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
	cursor.execute(query, params)
	conn.commit()

	if cursor.description:
		rows = []
		for row in cursor.fetchall():
			rows.append(dict(row))
	else:
		rows = []

	cursor.close()
	conn.close()

	return rows
