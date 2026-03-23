# SQLite бүртгэлийн веб апп

Энэ төсөл нь дараах боломжуудтай:
- Овог, нэр, утас, имэйлээр бүртгэл авах
- SQLite database-д хадгалах
- Имэйлийг зөв форматтай эсэхийг шалгах
- Давхардсан имэйл бүртгэхгүй байх
- Admin page-ээс бүх бүртгэлийг харах
- Excel файлаар татаж авах

## 1. Суулгах

Terminal / CMD дээр:

```bash
cd register_webapp
python -m venv .venv
```

### Windows
```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Ажиллуулах

```bash
python app.py
```

Дараа нь browser дээрээ:
- Үндсэн хуудас: http://127.0.0.1:5000/
- Admin login: http://127.0.0.1:5000/admin/login

## 3. Admin анхны эрх

- Username: `admin`
- Password: `admin123`

## 4. Нууц үг өөрчлөх

Windows CMD дээр түр хугацаанд ингэж өөрчилж ажиллуулж болно:

```bash
set ADMIN_USERNAME=myadmin
set ADMIN_PASSWORD=MyStrongPass123
python app.py
```

PowerShell ашиглаж байвал:

```powershell
$env:ADMIN_USERNAME="myadmin"
$env:ADMIN_PASSWORD="MyStrongPass123"
python app.py
```

## 5. SQLite database

Database файл: `register.db`

## 6. Excel export

Admin хэсэг рүү нэвтрээд `Excel татах` товч дарж `.xlsx` файлаар авна.
