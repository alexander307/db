"""
Database initialization script.
Creates the database and runs all Alembic migrations.

Usage:
    python3 init_db.py
"""
import subprocess
import sys
import os

DB_NAME = "user_db"
DB_USER = "u3432614_parsik1"
DB_PASS = "fQ2aD9aR5emZ0rX5"
DB_HOST = "localhost"
DB_PORT = "3306"


def create_database():
    """Create the database if it does not exist."""
    import pymysql
    conn = pymysql.connect(host=DB_HOST, port=int(DB_PORT), user=DB_USER, password=DB_PASS)
    cursor = conn.cursor()
    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conn.commit()
        print(f"Database '{DB_NAME}' is ready.")
    except Exception as e:
        print(f"Error creating database: {e}")
        sys.exit(1)
    finally:
        cursor.close()
        conn.close()


def run_migrations():
    """Run Alembic migrations."""
    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )
    if result.returncode != 0:
        print("Migration failed.")
        sys.exit(1)
    print("Migrations applied successfully.")


if __name__ == "__main__":
    print("Initializing user database...")
    create_database()
    run_migrations()
    print("Done.")
