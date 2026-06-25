from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

# 1. PROVIDER: Інформація про сам концерт (для каталогу, пошуку та фільтрів)
class Concert(models.Model):
    title = models.CharField(max_length=200, verbose_name="Назва концерту")
    artist = models.CharField(max_length=200, verbose_name="Виконавець")
    description = models.TextField(blank=True, verbose_name="Опис")
    date = models.DateTimeField(verbose_name="Дата та час проведення")
    location = models.CharField(max_length=200, verbose_name="Місце проведення")

    def __str__(self):
        return f"{self.title} - {self.artist}"
    
    CATEGORY_CHOICES = [
        ('music', '🎵 Музичний концерт'),
        ('standup', '🎤 Стендап'),
        ('theater', '🎭 Театр'),
        ('festival', '🎪 Фестиваль'),
    ]
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='music', verbose_name='Категорія')
    is_top = models.BooleanField(default=False, verbose_name='ТОП подія')
    is_selling_fast = models.BooleanField(default=False, verbose_name='Мало квитків (FOMO)')


# 2. SCHEDULE: Місця в залі на конкретний концерт
class Seat(models.Model):
    STATUS_CHOICES = [
        ('free', 'Вільне'),
        ('reserved', 'Заброньоване'),
        ('paid', 'Куплене'),
    ]

    concert = models.ForeignKey(Concert, on_delete=models.CASCADE, related_name='seats')
    row = models.IntegerField(verbose_name="Ряд")
    number = models.IntegerField(verbose_name="Місце")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Ціна")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='free', verbose_name="Статус")

    def __str__(self):
        return f"{self.concert.title} | Ряд {self.row}, Місце {self.number}"


# 3. CONSUMER + SCHEDULE: Бронювання місця з таймером на 10 хвилин
class Booking(models.Model):
    STATUS_CHOICES = [
        ('active', 'Активне бронювання'),
        ('paid', 'Оплачено'),
        ('expired', 'Протерміновано'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings') # Consumer
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE, related_name='bookings') # Schedule
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Час створення броні")

    def is_expired(self):
        # Автоматична перевірка таймера резерву на 10 хвилин (вимога ТЗ)
        if self.status == 'active' and timezone.now() > self.created_at + timedelta(minutes=10):
            return True
        return False