import sqlite3
from pathlib import Path

# Define where the database will be stored
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "business_cases.db"


def initialize_database():

    # Connect to the database
    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    # Create the business_cases table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS business_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            monthly_hours REAL NOT NULL,
            hourly_rate REAL NOT NULL,
            automation_percentage REAL NOT NULL,
            implementation_cost REAL NOT NULL,
            annual_maintenance REAL NOT NULL,
            annual_hours_saved REAL NOT NULL,
            annual_gross_value REAL NOT NULL,
            annual_net_value REAL NOT NULL,
            first_year_net_benefit REAL NOT NULL,
            payback_months REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Inspect the existing database schema.
    cursor.execute("PRAGMA table_info(business_cases)")

    existing_columns = {
        row[1] for row in cursor.fetchall()
    }

    # Add record ownership without deleting existing data.
    if "owner_id" not in existing_columns:
        cursor.execute("""
            ALTER TABLE business_cases
            ADD COLUMN owner_id TEXT
        """)

    connection.commit()
    connection.close()

def save_business_case(
    title,
    description,
    assumptions,
    results,
    owner_id
):
    """
    Save a financial business case to SQLite.

    Returns the unique ID of the saved business case.
    """
    if not owner_id:
        raise ValueError("Authenticated owner required")

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO business_cases (
                title,
                description,
                monthly_hours,
                hourly_rate,
                automation_percentage,
                implementation_cost,
                annual_maintenance,
                annual_hours_saved,
                annual_gross_value,
                annual_net_value,
                first_year_net_benefit,
                payback_months,
                owner_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                description,
                assumptions["monthly_hours"],
                assumptions["hourly_rate"],
                assumptions["automation_percentage"],
                assumptions["implementation_cost"],
                assumptions["annual_maintenance"],
                results["annual_hours_saved"],
                results["annual_gross_value"],
                results["annual_net_value"],
                results["first_year_net_benefit"],
                results["payback_months"],
                owner_id
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()

def get_business_case(business_case_id, owner_id):
    """Retrieve a business case belonging to the authenticated user."""

    if not owner_id:
        raise ValueError("Authenticated owner required")

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM business_cases
            WHERE id = ? AND owner_id = ?
            """,
            (business_case_id, owner_id)
        )

        record = cursor.fetchone()
        return dict(record) if record else None

    finally:
        connection.close()

if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")
