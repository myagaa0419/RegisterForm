# Register Web App (Python/Flask) — Excel-д бүртгэнэ

## 1) VS Code дээр нээх
1. Энэ folder-оо unzip хийнэ
2. VS Code → **File → Open Folder** → `register_webapp` folder-оо сонгоно

## 2) Virtual environment үүсгээд шаардлагатай сангууд суулгах
Windows (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Mac/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3) Ажиллуулах
```bash
python app.py
```

Дараа нь browser дээр:
- http://127.0.0.1:5000

## 4) Excel файл хаана үүсэх вэ?
- `data/Register.xlsx` гэсэн зам дээр автоматаар үүснэ.
- Бүртгэл бүр **шинэ мөр** болж нэмэгдэнэ.

## 5) Email формат шалгах жишээ
- `boldoo@example.com`
- `user.name+tag@domain.mn`

## 6) Түгээмэл алдаа
- `ModuleNotFoundError` → `pip install -r requirements.txt` хийгээгүй
- Порт давхацвал `app.py` дээр `port=5000`-г өөрчилж болно
