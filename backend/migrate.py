from backend.database import get_connection


def add_column_if_not_exists(cursor, table, column_def):
    # Try to add column (ignore if already exists)
    try:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column_def}")
    except Exception:
        pass


def main():
    conn = get_connection()
    cursor = conn.cursor()

    add_column_if_not_exists(cursor, "alerts", "analyst_verdict TEXT")
    add_column_if_not_exists(cursor, "alerts", "analyst_comment TEXT")
    add_column_if_not_exists(cursor, "alerts", "verdict_time TEXT")

    conn.commit()
    conn.close()

    print("✅ Migration completed: analyst feedback columns added (if not already present).")


if __name__ == "__main__":
    main()
