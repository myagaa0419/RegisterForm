from __future__ import annotations

import io
import os
import re
import sqlite3
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from openpyxl import Workbook

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "register.db"
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_PATTERN = re.compile(r"^[0-9]{8}$")

app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exception=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            last_name TEXT NOT NULL,
            first_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL
        )
        """
    )
    db.commit()
    db.close()


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Эхлээд admin эрхээр нэвтэрнэ үү.", "warning")
            return redirect(url_for("admin_login"))
        return view_func(*args, **kwargs)

    return wrapped_view


@app.route("/", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        last_name = request.form.get("last_name", "").strip()
        first_name = request.form.get("first_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()

        if not last_name or not first_name or not phone or not email:
            flash("Бүх талбарыг заавал бөглөнө үү.", "danger")
            return render_template("index.html")

        if not PHONE_PATTERN.match(phone):
            flash("Утасны дугаар 8 оронтой тоо байх ёстой.", "danger")
            return render_template("index.html")

        if not EMAIL_PATTERN.match(email):
            flash("Имэйл хаягийг зөв форматаар оруулна уу. Жишээ: name@example.com", "danger")
            return render_template("index.html")

        try:
            db = get_db()
            db.execute(
                """
                INSERT INTO registrations (last_name, first_name, phone, email, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (last_name, first_name, phone, email, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            db.commit()
            flash("Бүртгэл амжилттай хадгалагдлаа.", "success")
            return redirect(url_for("register"))
        except sqlite3.IntegrityError:
            flash("Энэ имэйл өмнө нь бүртгэгдсэн байна.", "warning")

    return render_template("index.html")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            flash("Admin хэсэгт амжилттай нэвтэрлээ.", "success")
            return redirect(url_for("admin_dashboard"))

        flash("Нэвтрэх нэр эсвэл нууц үг буруу байна.", "danger")

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    flash("Системээс гарлаа.", "info")
    return redirect(url_for("admin_login"))


@app.route("/admin")
@login_required
def admin_dashboard():
    db = get_db()
    rows = db.execute(
        "SELECT id, last_name, first_name, phone, email, created_at FROM registrations ORDER BY id DESC"
    ).fetchall()
    return render_template("admin.html", rows=rows)


@app.route("/admin/export")
@login_required
def export_excel():
    db = get_db()
    rows = db.execute(
        "SELECT id, last_name, first_name, phone, email, created_at FROM registrations ORDER BY id DESC"
    ).fetchall()

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Registrations"
    sheet.append(["ID", "Овог", "Нэр", "Утас", "Имэйл", "Бүртгүүлсэн огноо"])

    for row in rows:
        sheet.append([
            row["id"],
            row["last_name"],
            row["first_name"],
            row["phone"],
            row["email"],
            row["created_at"],
        ])

    for column_cells in sheet.columns:
        max_length = 0
        column_letter = column_cells[0].column_letter
        for cell in column_cells:
            value = str(cell.value) if cell.value is not None else ""
            max_length = max(max_length, len(value))
        sheet.column_dimensions[column_letter].width = max_length + 4

    output = io.BytesIO()
    workbook.save(output)
    output.seek(0)

    filename = f"register_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
