import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[1] / ".env")


DATABASE_NAME = "applications.db"
DATABASE_URL = os.getenv("DATABASE_URL")


def _is_postgres():
    return bool(DATABASE_URL)


def _postgres_url():
    if DATABASE_URL.startswith("postgres://"):
        return DATABASE_URL.replace("postgres://", "postgresql://", 1)
    return DATABASE_URL


def get_connection():
    if _is_postgres():
        import psycopg

        return psycopg.connect(_postgres_url())

    return sqlite3.connect(DATABASE_NAME)


def execute(cursor, sql, params=()):
    if _is_postgres():
        sql = sql.replace("?", "%s")
    return cursor.execute(sql, params)


def initialize_database():

    conn = get_connection()
    cursor = conn.cursor()

    if _is_postgres():
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id SERIAL PRIMARY KEY,

                company TEXT,
                job_title TEXT,
                job_url TEXT,

                cover_letter TEXT,
                resume TEXT,
                ats_analysis TEXT,

                ats_score INTEGER,

                status TEXT,

                output_file TEXT,
                user_id INTEGER REFERENCES users(id),

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute("ALTER TABLE applications ADD COLUMN IF NOT EXISTS user_id INTEGER")
    else:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                company TEXT,
                job_title TEXT,
                job_url TEXT,

                cover_letter TEXT,
                resume TEXT,
                ats_analysis TEXT,

                ats_score INTEGER,

                status TEXT,

                output_file TEXT,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            """
        )

        cursor.execute("PRAGMA table_info(applications)")
        columns = {row[1] for row in cursor.fetchall()}
        if "user_id" not in columns:
            cursor.execute("ALTER TABLE applications ADD COLUMN user_id INTEGER")

    conn.commit()
    conn.close()
