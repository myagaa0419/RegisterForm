from flask import Flask, render_template, request, redirect, url_for, flash
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
import os
import re
from datetime import datetime

app = Flask(__name__)
app.secret_key = "change-this-to-a-random-string"

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
EXCEL_PATH = os.path.join(DATA_DIR, "Register.xlsx")

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

def ensure_excel_file():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(EXCEL_PATH):
        wb = Workbook()
        ws = wb.active
        ws.title = "Register"

        headers = ["Овог", "Нэр", "Утасны дугаар", "Имэйл", "Бүртгэсэн огноо"]
        ws.append(headers)

        # Багануудын өргөнийг жаахан тааруулъя
        widths = [18, 18, 18, 28, 20]
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w

        wb.save(EXCEL_PATH)

def append_row(last_name: str, first_name: str, phone: str, email: str):
    ensure_excel_file()
    wb = load_workbook(EXCEL_PATH)
    ws = wb["Register"] if "Register" in wb.sheetnames else wb.active

    ws.append([
        last_name,
        first_name,
        phone,
        email,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ])

    wb.save(EXCEL_PATH)

def normalize_phone(phone: str) -> str:
    # Зөвхөн тоо үлдээнэ (spacing, dash гэх мэтийг арилгана)
    digits = re.sub(r"\D", "", phone or "")
    return digits

def validate_form(last_name: str, first_name: str, phone: str, email: str):
    errors = []
    if not last_name.strip():
        errors.append("Овог хоосон байна.")
    if not first_name.strip():
        errors.append("Нэр хоосон байна.")

    phone_digits = normalize_phone(phone)
    if not phone_digits:
        errors.append("Утасны дугаар хоосон байна.")
    elif len(phone_digits) < 8:
        errors.append("Утасны дугаар хамгийн багадаа 8 оронтой байх ёстой.")
    # (Хүсвэл Монголын 8 оронтой дүрмээр хатуу шалгаж болно)

    if not email.strip():
        errors.append("Имэйл хоосон байна.")
    elif not EMAIL_REGEX.match(email.strip()):
        errors.append("Имэйлийн формат буруу байна. Ж: boldoo@example.com")

    return errors, phone_digits

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        last_name = request.form.get("last_name", "")
        first_name = request.form.get("first_name", "")
        phone = request.form.get("phone", "")
        email = request.form.get("email", "")

        errors, phone_digits = validate_form(last_name, first_name, phone, email)
        if errors:
            for e in errors:
                flash(e, "danger")
            # form дээр буцааж харуулахын тулд value-уудыг дамжуулна
            return render_template(
                "index.html",
                last_name=last_name,
                first_name=first_name,
                phone=phone,
                email=email,
            )

        append_row(last_name.strip(), first_name.strip(), phone_digits, email.strip())
        flash("Бүртгэл амжилттай хийгдлээ ✅", "success")
        return redirect(url_for("index"))

    return render_template("index.html")

if __name__ == "__main__":
    ensure_excel_file()
    app.run(host="127.0.0.1", port=5000, debug=True)
