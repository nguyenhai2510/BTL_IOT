from datetime import datetime
import requests
from config import ESP32_IP
from detector import camera_connected
from database import get_connection

def insert_product(color,shift_id = None):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO products(
            detect_time,
            color,
            shift_id
        )
        VALUES (?,?,?)
        """,
        (
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            color,
            shift_id
        )
    )

    conn.commit()

    conn.close()

def get_today_statistics():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT color,
               COUNT(*)
        FROM products
        WHERE DATE(detect_time)=DATE('now')
        GROUP BY color
    """)

    data = cursor.fetchall()

    conn.close()

    return data

def get_today_total():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE DATE(detect_time)=DATE('now')
    """)

    total = cursor.fetchone()[0]

    conn.close()

    return total

def get_latest_products(limit=100):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM products
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,)
    )

    data = cursor.fetchall()

    conn.close()

    return data

def get_color_count(color):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE DATE(detect_time)=DATE('now')
        AND color=?
    """, (color,))

    total = cursor.fetchone()[0]

    conn.close()

    return total

def delete_all_products():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM products"
    )

    conn.commit()

    conn.close()

def save_settings(
    servo1,
    servo2
):
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        UPDATE settings
        SET servo1_color=?,
            servo2_color=?
        WHERE id=1
    """, (
        servo1,
        servo2
    ))

    conn.commit()

    conn.close()

def get_settings():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            servo1_color,
            servo2_color
        FROM settings
        WHERE id=1
    """)

    data = cursor.fetchone()

    conn.close()

    if data is None:
        return ("red", "blue")

    return data

def get_user(username):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            username,
            password,
            role
        FROM users
        WHERE username=?
    """, (username,))

    user = cursor.fetchone()

    conn.close()

    return user

def get_all_users():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            username,
            role
        FROM users
        ORDER BY id
    """)

    users = cursor.fetchall()

    conn.close()

    return users

def create_user(
    username,
    password,
    role
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO users(
            username,
            password,
            role
        )
        VALUES(?,?,?)
    """, (
        username,
        password,
        role
    ))

    conn.commit()

    conn.close()

def delete_user(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM users
        WHERE id=?
    """, (user_id,))

    conn.commit()

    conn.close()

def get_system_status():

    status = {
        "esp32": "offline",
        "wifi": "unknown",
        "ip": "-",
        "servo1": "unknown",
        "servo2": "unknown"
    }

    try:

        response = requests.get(
            f"http://{ESP32_IP}/status",
            timeout=2
        )

        if response.status_code == 200:

            data = response.json()

            status["esp32"] = "online"

            status["wifi"] = data["wifi"]

            status["ip"] = data["ip"]

            status["servo1"] = (
                "busy"
                if data["servo1_busy"]
                else "idle"
            )

            status["servo2"] = (
                "busy"
                if data["servo2_busy"]
                else "idle"
            )

    except Exception:
        pass

    return status

def start_shift(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        UPDATE shifts
        SET
            end_time=?,
            status='closed'
        WHERE status='active'
    """, (
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
    ))

    cursor.execute("""
        INSERT INTO shifts(
            user_id,
            start_time,
            status
        )
        VALUES(
            ?,
            ?,
            'active'
        )
    """, (
        user_id,
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    ))

    conn.commit()

    shift_id = cursor.lastrowid

    conn.close()

    return shift_id

def end_shift(shift_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        UPDATE shifts
        SET
            end_time=?,
            status='closed'
        WHERE id=?
    """, (
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        shift_id
    ))

    conn.commit()

    conn.close()

def get_active_shift(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT id
        FROM shifts
        WHERE
            user_id=?
            AND status='active'
        ORDER BY id DESC
        LIMIT 1
    """, (user_id,))

    data = cursor.fetchone()

    conn.close()

    return data


def get_current_active_shift():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT id
        FROM shifts
        WHERE status='active'
        ORDER BY id DESC
        LIMIT 1
    """)

    data = cursor.fetchone()

    conn.close()

    return data


def get_shift_history():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.id,
            u.username,
            s.start_time,
            s.end_time,
            s.status
        FROM shifts s
        JOIN users u
            ON s.user_id = u.id
        ORDER BY s.id DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data

def get_shift_statistics():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.id,
            u.username,
            COUNT(p.id),

            COALESCE(
                SUM(
                    CASE
                        WHEN p.color='red'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            ),

            COALESCE(
                SUM(
                    CASE
                        WHEN p.color='green'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            ),

            COALESCE(
                SUM(
                    CASE
                        WHEN p.color='blue'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            ),

            COALESCE(
                SUM(
                    CASE
                        WHEN p.color='yellow'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            )

        FROM shifts s

        JOIN users u
            ON s.user_id = u.id

        LEFT JOIN products p
            ON p.shift_id = s.id

        GROUP BY s.id

        ORDER BY s.id DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data

def get_shift_statistics_by_date(date):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.id,
            u.username,
            COUNT(p.id),

            COALESCE(
                SUM(
                    CASE
                        WHEN p.color='red'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            ),

            COALESCE(
                SUM(
                    CASE
                        WHEN p.color='green'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            ),

            COALESCE(
                SUM(
                    CASE
                        WHEN p.color='blue'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            ),

            COALESCE(
                SUM(
                    CASE
                        WHEN p.color='yellow'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            )

        FROM shifts s

        JOIN users u
            ON s.user_id = u.id

        LEFT JOIN products p
            ON p.shift_id = s.id

        WHERE DATE(s.start_time)=?

        GROUP BY s.id

        ORDER BY s.id DESC
    """, (date,))

    data = cursor.fetchall()

    conn.close()

    return data