from flask import Flask
from flask import render_template
from flask import request
from flask import redirect
from flask import url_for
from flask import session
import requests
from config import ESP32_IP
from detector import start_camera
from udp_listener import start_udp_listener
from database import init_database
import udp_listener

from models import (
    get_today_total,
    get_today_statistics,
    get_latest_products,
    save_settings,
    get_settings,
    get_user,
    get_all_users,
    create_user,
    delete_user,
    get_system_status,
    start_shift,
    end_shift,
    get_shift_history,
    get_shift_statistics,
    get_shift_statistics_by_date
)
app = Flask(__name__)
app.secret_key = "iot_color_sort_2026"

@app.route("/home")
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(
            url_for("dashboard")
        )

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        user = get_user(username)

        if user and user[2] == password:

            session["user_id"] = user[0]
            session["username"] = user[1]
            session["role"] = user[3]
            session["user_id"] = user[0]
            session["username"] = user[1]
            session["role"] = user[3]

            shift_id = start_shift(user[0])

            session["shift_id"] = shift_id
            udp_listener.CURRENT_SHIFT_ID = shift_id
            return redirect(url_for("dashboard"))

        return "Invalid username or password"

    return render_template("login.html")

@app.route("/logout")
def logout():
    if "shift_id" in session:
        end_shift(
            session["shift_id"]
        )

    udp_listener.CURRENT_SHIFT_ID = None
    session.clear()

    return redirect(url_for("login"))


@app.route("/")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    total = get_today_total()

    stats = get_today_statistics()

    status = get_system_status()

    return render_template(
        "dashboard.html",
        total=total,
        stats=stats,
        status=status
    )


@app.route("/history")
def history():

    if "user_id" not in session:
        return redirect(url_for("login"))

    products = get_latest_products()

    return render_template(
        "history.html",
        products=products
    )


@app.route("/setting")
def setting():

    if "user_id" not in session:
        return redirect(url_for("login"))

    servo1, servo2 = get_settings()

    return render_template(
        "setting.html",
        servo1=servo1,
        servo2=servo2
    )


@app.route("/save-setting", methods=["POST"])
def save_setting():
    if "user_id" not in session:
        return redirect(url_for("login"))

    servo1 = request.form.get("servo1")
    servo2 = request.form.get("servo2")

    if servo1 == servo2:

        return "Servo 1 and Servo 2 cannot have the same color"

    try:

        response = requests.get(
            f"http://{ESP32_IP}/save",
            params={
                "servo1": servo1,
                "servo2": servo2
            },
            timeout=2
        )

        if response.status_code == 200:

            save_settings(
                servo1,
                servo2
            )

            print(
                "[ESP32 CONFIG]",
                response.text
            )
        else:
            return "ESP32 rejected configuration"
    except Exception as e:
        print(
            "[CONFIG ERROR]",
            e
        )
        return "Cannot connect to ESP32"
    return redirect(
        url_for("setting")
    )

@app.route("/users")
def users():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "admin":
        return "Access Denied"

    users_list = get_all_users()

    return render_template(
        "users.html",
        users=users_list
    )

@app.route("/system-status")
def system_status():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "admin":
        return "Access Denied"

    status = get_system_status()

    return render_template(
        "system_status.html",
        status=status
    )

@app.route(
    "/add-user",
    methods=["POST"]
)
def add_user_route():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "admin":
        return "Access Denied"

    username = request.form.get(
        "username"
    )

    password = request.form.get(
        "password"
    )

    role = request.form.get(
        "role"
    )

    try:
        if not username or not password or not role:
            return "Missing information"

        create_user(
            username,
            password,
            role
        )

    except Exception as e:

        return str(e)

    return redirect(
        url_for("users")
    )

@app.route("/delete-user/<int:user_id>")
def delete_user_route(user_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "admin":
        return "Access Denied"

    if user_id == session["user_id"]:
        return "Cannot delete current admin"

    delete_user(user_id)

    return redirect(
        url_for("users")
    )


@app.route("/shift-report")
def shift_report():

    if "user_id" not in session:
        return redirect(
            url_for("login")
        )

    if session["role"] != "admin":
        return "Access Denied"

    selected_date = request.args.get(
        "date"
    )

    if selected_date:

        shifts = get_shift_statistics_by_date(
            selected_date
        )

    else:

        shifts = get_shift_statistics()

    return render_template(
        "shift_report.html",
        shifts=shifts,
        selected_date=selected_date
    )


if __name__ == "__main__":

    init_database()

    servo1, servo2 = get_settings()

    try:

        response = requests.get(
            f"http://{ESP32_IP}/save",
            params={
                "servo1": servo1,
                "servo2": servo2
            },
            timeout=2
        )

        print(
            "[RESTORE CONFIG]",
            response.text
        )

    except Exception as e:

        print(
            "[RESTORE ERROR]",
            e
        )

    start_camera()

    start_udp_listener()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=False
    )



