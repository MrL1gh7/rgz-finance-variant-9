from decimal import Decimal

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from finance_app.config import FLASK_HOST, FLASK_PORT, SECRET_KEY
from finance_app.db import get_connection
from finance_app.services import convert_rubles, fetch_rate, normalize_currency, normalize_sort


app = Flask(__name__)
app.secret_key = SECRET_KEY


def current_user_id():
    return session.get("user_id")


def wants_json():
    return request.is_json or "application/json" in request.headers.get("Accept", "")


def payload():
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form


def require_auth():
    if not current_user_id():
        if wants_json():
            return jsonify({"message": "AUTH REQUIRED"}), 401
        flash("Необходимо войти в систему.")
        return redirect(url_for("login"))
    return None


@app.get("/")
def index():
    if current_user_id():
        return redirect(url_for("operations"))
    return redirect(url_for("login"))


@app.route("/reg", methods=["GET", "POST"])
def reg():
    if request.method == "GET":
        return render_template("reg.html")

    data = payload()
    name = (data.get("login") or data.get("name") or "").strip()
    password = data.get("password") or ""

    if not name or not password:
        return jsonify({"message": "LOGIN AND PASSWORD REQUIRED"}), 400

    with get_connection() as conn:
        existing = conn.execute("SELECT id FROM users WHERE name = %s", (name,)).fetchone()
        if existing:
            return jsonify({"message": "USER ALREADY EXISTS"}), 409

        user = conn.execute(
            "INSERT INTO users (name, password_hash) VALUES (%s, %s) RETURNING id",
            (name, generate_password_hash(password)),
        ).fetchone()

    session["user_id"] = user["id"]
    session["user_name"] = name

    if wants_json():
        return jsonify({"message": "REGISTERED", "user_id": user["id"]}), 201

    flash("Регистрация выполнена.")
    return redirect(url_for("operations"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    data = payload()
    name = (data.get("login") or data.get("name") or "").strip()
    password = data.get("password") or ""

    with get_connection() as conn:
        user = conn.execute("SELECT * FROM users WHERE name = %s", (name,)).fetchone()

    if not user or not check_password_hash(user["password_hash"], password):
        if wants_json():
            return jsonify({"message": "INVALID CREDENTIALS"}), 401
        flash("Неверный логин или пароль.")
        return redirect(url_for("login"))

    session["user_id"] = user["id"]
    session["user_name"] = user["name"]

    if wants_json():
        return jsonify({"message": "LOGGED IN", "user_id": user["id"]}), 200

    return redirect(url_for("operations"))


@app.post("/logout")
def logout():
    session.clear()
    flash("Вы вышли из системы.")
    return redirect(url_for("login"))


@app.route("/add_operation", methods=["GET", "POST"])
def add_operation():
    auth_response = require_auth()
    if auth_response:
        return auth_response

    if request.method == "GET":
        return render_template("add_operation.html")

    data = payload()
    operation_type = data.get("type_operation")
    operation_date = data.get("date")

    try:
        operation_sum = Decimal(str(data.get("sum")))
    except Exception:
        return jsonify({"message": "INVALID SUM"}), 400

    if operation_type not in {"income", "expense"}:
        return jsonify({"message": "INVALID OPERATION TYPE"}), 400

    if operation_sum <= 0:
        return jsonify({"message": "SUM MUST BE POSITIVE"}), 400

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO operations (date, sum, user_id, type_operation)
            VALUES (%s, %s, %s, %s)
            """,
            (operation_date, operation_sum, current_user_id(), operation_type),
        )

    if wants_json():
        return jsonify({"message": "OPERATION ADDED"}), 200

    flash("Операция добавлена.")
    return redirect(url_for("operations"))


@app.get("/operations")
def operations():
    auth_response = require_auth()
    if auth_response:
        return auth_response

    currency = normalize_currency(request.args.get("currency"))
    sort_value = request.args.get("sort", "desc")
    sort_direction = normalize_sort(sort_value)

    try:
        rate = fetch_rate(currency)

        with get_connection() as conn:
            rows = conn.execute(
                f"""
                SELECT id, date, sum, type_operation
                FROM operations
                WHERE user_id = %s
                ORDER BY date {sort_direction}, id {sort_direction}
                """,
                (current_user_id(),),
            ).fetchall()

        operations_view = [
            {
                "id": row["id"],
                "date": row["date"],
                "sum": row["sum"],
                "converted_sum": convert_rubles(row["sum"], rate),
                "type_operation": row["type_operation"],
            }
            for row in rows
        ]
    except Exception:
        if wants_json():
            return jsonify({"message": "UNEXPECTED ERROR"}), 500
        flash("Ошибка при загрузке операций.")
        return render_template(
            "operations.html",
            operations=[],
            currency=currency,
            sort="desc" if sort_direction == "DESC" else "asc",
            rate=None,
        ), 500

    if wants_json():
        return jsonify(
            {
                "currency": currency,
                "sort": "asc" if sort_direction == "ASC" else "desc",
                "operations": operations_view,
            }
        ), 200

    return render_template(
        "operations.html",
        operations=operations_view,
        currency=currency,
        sort="asc" if sort_direction == "ASC" else "desc",
        rate=rate,
    )


if __name__ == "__main__":
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=True)

