import sqlite3
import os
from config import DATABASE_PATH


def get_connection():

    conn = sqlite3.connect(
        DATABASE_PATH
    )

    conn.execute(
        "PRAGMA foreign_keys = ON"
    )

    return conn

def init_database():

    os.makedirs(
        "database",
        exist_ok=True
    )

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings(
        id INTEGER PRIMARY KEY,
        servo1_color TEXT NOT NULL,
        servo2_color TEXT NOT NULL
    )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO settings(
            id,
            servo1_color,
            servo2_color
        )
        VALUES(
            1,
            'red',
            'blue'
        )
        """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
        """)

    cursor.execute("""
        INSERT OR IGNORE INTO users(
            id,
            username,
            password,
            role
        )
        VALUES(
            1,
            'admin',
            'admin@123',
            'admin'
        )
        """)

    cursor.execute("""
        INSERT OR IGNORE INTO users(
            id,
            username,
            password,
            role
        )
        VALUES(
            2,
            'B22DVCN294',
            'Thanh2712200!!!',
            'user'
        )
        """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS shifts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT,
            status TEXT NOT NULL,

            FOREIGN KEY(user_id)
            REFERENCES users(id)
        )
        """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        detect_time TEXT NOT NULL,
        color TEXT NOT NULL,
        image_path TEXT,
        confidence REAL,
        shift_id INTEGER,

        FOREIGN KEY(shift_id)
        REFERENCES shifts(id)
    )
    """)

    conn.commit()
    conn.close()