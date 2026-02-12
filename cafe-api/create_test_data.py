import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cafe_api.settings')
django.setup()

from core.models import User, Dish, Shift
from django.contrib.auth.hashers import make_password

def create_test_data():
    """Создание тестовых данных"""
    
    # Создание тестовых блюд
    dishes_data = [
        {
            "name": "Меренговый рулет, малина",
            "description": "Нежный меренговый рулет со свежей малиной",
            "price": 450,
            "category": "Десерты",
            "preparation_time": 15
        },
        {
            "name": "Трайфл Наполеон",
            "description": "Классический трайфл с заварным кремом",
            "price": 380,
            "category": "Десерты",
            "preparation_time": 10
        },
        {
            "name": "Чизкейк Нью-Йорк",
            "description": "Классический чизкейк с ягодным соусом",
            "price": 520,
            "category": "Десерты",
            "preparation_time": 20
        },
        {
            "name": "Эклер ванильный",
            "description": "Заварное пирожное с ванильным кремом",
            "price": 180,
            "category": "Выпечка",
            "preparation_time": 5
        },
        {
            "name": "Круассан с шоколадом",
            "description": "Слоеное тесто с шоколадной начинкой",
            "price": 220,
            "category": "Выпечка",
            "preparation_time": 5
        },
        {
            "name": "Капучино",
            "description": "Кофе с молочной пенкой",
            "price": 250,
            "category": "Напитки",
            "preparation_time": 3
        },
        {
            "name": "Латте",
            "description": "Кофе с большим количеством молока",
            "price": 280,
            "category": "Напитки",
            "preparation_time": 3
        }
    ]
    
    for dish_data in dishes_data:
        dish, created = Dish.objects.get_or_create(
            name=dish_data["name"],
            defaults=dish_data
        )
        if created:
            print(f"✓ Создано блюдо: {dish.name}")
        else:
            print(f"→ Блюдо уже существует: {dish.name}")
    
    print(f"\n✅ Создано {Dish.objects.count()} блюд")
    print("=" * 50)

if __name__ == "__main__":
    create_test_data()