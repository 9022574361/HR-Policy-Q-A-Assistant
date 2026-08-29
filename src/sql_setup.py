"""
Sets up a small SQLite database representing 'employee records'.
This gives our agent a second, structured data source alongside the
unstructured RAG documents — a common real-world pattern (docs + database).
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "employees.db")


def create_database():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS employees")
    cur.execute("""
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY,
            name TEXT,
            department TEXT,
            leaves_taken INTEGER,
            leaves_remaining INTEGER,
            join_date TEXT
        )
    """)

    sample_data = [
        (1, "Riya Sharma", "Data Science", 5, 13, "2024-01-15"),
        (2, "Arjun Mehta", "Engineering", 8, 10, "2023-06-01"),
        (3, "Kavya Nair", "Data Science", 2, 16, "2024-03-20"),
        (4, "Sameer Khan", "Product", 12, 6, "2022-11-10"),
        (5, "Priya Iyer", "Data Science", 0, 18, "2025-02-01"),
    ]
    cur.executemany("INSERT INTO employees VALUES (?, ?, ?, ?, ?, ?)", sample_data)
    conn.commit()
    conn.close()
    print(f"Database created at {DB_PATH} with {len(sample_data)} records")


if __name__ == "__main__":
    create_database()
