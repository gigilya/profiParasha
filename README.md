# Вертуальное окружение
cd cafe-api
python -m venv venv
venv\Scripts\activate     

# Установка зависимостей
pip install -r requirements.txt

# Применение миграций
python manage.py makemigrations core
python manage.py migrate

# Запуск сервера
python manage.py ensure_admin && python manage.py runserver

- API: http://127.0.0.1:8000/

- Swagger документация: http://127.0.0.1:8000//swagger/

- Админ-панель: http://127.0.0.1:8000//admin/

# Пользователь Администратор
- admin
- Admin123!