import os
import django
from datetime import timedelta
from django.utils import timezone

# Налаштування оточення Django для скрипта
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from tickets.models import Concert, Seat

def seed_db():
    print("Очищення старої бази...")
    Concert.objects.all().delete()
    
    now = timezone.now()

    concerts_data = [
        {
            "title": "Великий стадіонний концерт «Той день»",
            "artist": "Океан Ельзи",
            "date": now + timedelta(days=30),
            "category": "music",
            "is_top": True,
            "is_selling_fast": True,
            "seat_price": 500.00
        },
        {
            "title": "Стендап-вечір «Без цензури»",
            "artist": "Василь Байдак",
            "date": now + timedelta(days=15),
            "category": "standup",
            "is_top": True,
            "is_selling_fast": False,
            "seat_price": 350.00
        },
        {
            "title": "Вистава «Кайдашева сім'я»",
            "artist": "Національний театр",
            "date": now + timedelta(days=45),
            "category": "theater",
            "is_top": False,
            "is_selling_fast": True,
            "seat_price": 400.00
        },
        {
            "title": "Фестиваль вуличної їжі та музики",
            "artist": "Різні виконавці",
            "date": now + timedelta(days=10),
            "category": "festival",
            "is_top": False,
            "is_selling_fast": False,
            "seat_price": 200.00
        }
    ]

    for data in concerts_data:
        # Витягуємо ціну, щоб не передавати її в модель Concert
        price = data.pop('seat_price')
        
        # Створюємо концерт
        concert = Concert.objects.create(**data)
        print(f"Створено концерт: {concert.title}")

        # Генеруємо 50 місць (5 рядів по 10 місць)
        seats_to_create = []
        for row in range(1, 6):
            for num in range(1, 11):
                seats_to_create.append(
                    Seat(concert=concert, row=row, number=num, price=price, status='free')
                )
        
        # Масове збереження місць (набагато швидше, ніж зберігати по одному)
        Seat.objects.bulk_create(seats_to_create)
        print(f"  -> Додано 50 місць для концерту.")

    print("\n✅ Базу успішно наповнено! Можете перевіряти сайт.")

if __name__ == '__main__':
    seed_db()