# AviaAdmin — Панель администратора сервиса авиабилетов и бронирований

Веб-приложение на **Flask + MySQL (SQLAlchemy)** для управления базой авиакомпаний, расписанием рейсов, тарифами, статистикой бронирований и журналом операций администратора.

## Стек технологий
- Python 3.11, Flask 3.0.3
- Flask-SQLAlchemy, PyMySQL (MySQL)
- Flask-Login, Werkzeug Security
- Flask-WTF (валидация и CSRF-защита)
- Jinja2, HTML5 / CSS3

## Быстрый запуск

1. Создайте и активируйте виртуальное окружение:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Установите зависимости:
```powershell
pip install -r requirements.txt
```

3. Скопируйте `.env.example` в `.env` и укажите параметры подключения к MySQL.

4. Создайте базу данных и примените seed-скрипт:
```powershell
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS avia_booking DEFAULT CHARACTER SET utf8mb4;"
mysql -u root -p avia_booking < seeds/admin_seed.sql
```

5. Запустите приложение:
```powershell
python app.py
```

Панель будет доступна по адресу: `http://127.0.0.1:5000/login` (логин по умолчанию: `admin`, пароль: `Admin123!`).
