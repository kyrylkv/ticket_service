from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Concert, Seat, Booking
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.http import HttpResponseBadRequest
from django.views.decorators.cache import cache_page
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import HttpResponse, HttpResponseBadRequest

# 1. КАТАЛОГ КОНЦЕРТІВ (з базовим пошуком)
# @cache_page(60 * 15) # Поки що закоментовано для розробки
def concert_list(request):
    query = request.GET.get('q', '')
    category_filter = request.GET.get('category', '') # Ловимо категорію з URL

    # Беремо всі концерти
    concerts = Concert.objects.all()

    # Фільтр по пошуку
    if query:
        concerts = concerts.filter(title__icontains=query)
    
    # Фільтр по категорії
    if category_filter:
        concerts = concerts.filter(category=category_filter)

    # Окремо дістаємо ТОП події (наприклад, перші 3)
    top_concerts = Concert.objects.filter(is_top=True)[:3]

    return render(request, 'concert_list.html', {
        'concerts': concerts,
        'top_concerts': top_concerts,
        'query': query,
    })

# 2. СТОРІНКА КОНЦЕРТУ З ВИБОРОМ МІСЦЬ
def concert_detail(request, concert_id):
    concert = get_object_or_404(Concert, id=concert_id)
    # Дістаємо всі місця цього концерту, відсортовані за рядами та номерами
    seats = Seat.objects.filter(concert=concert).order_by('row', 'number')
    
    return render(request, 'tickets/concert_detail.html', {'concert': concert, 'seats': seats})

# 3. ФУНКЦІЯ БРОНЮВАННЯ МІСЦЯ (з вимогами Concurrency та таймером)
@csrf_exempt
# @login_required # Тепер сюди пустить тільки авторизованих
def book_seat(request, seat_id):
    if request.method == 'POST':
        with transaction.atomic():
            try:
                seat = Seat.objects.select_for_update().get(id=seat_id)
            except Seat.DoesNotExist:
                return HttpResponseBadRequest("Місце не існує")

            if seat.status == 'free':
                seat.status = 'reserved'
                seat.save()

                current_user = request.user if request.user.is_authenticated else User.objects.get(id=1)

                # Створюємо бронь на реального юзера
                Booking.objects.create(
                    user=request.user,
                    seat=seat,
                    status='active'
                )
                return redirect('concert_detail', concert_id=seat.concert.id)
            else:
                return HttpResponseBadRequest("Місце вже заброньовано")
    return redirect('concert_list')

# 4. ЗАГЛУШКА ОПЛАТИ (Вимога ТЗ)
@login_required
def pay_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    # Якщо бронь ще активна і 10 хвилин не пройшли
    if not booking.is_expired() and booking.status == 'active':
        with transaction.atomic():
            booking.status = 'paid'
            booking.save()
            
            seat = booking.seat
            seat.status = 'paid'
            seat.save()
            
    return redirect('user_profile') # Перенаправляємо в кабінет

# 5. ОСОБИСТИЙ КАБІНЕТ З ІСТОРІЄЮ ПОКУПОК
@login_required
def user_profile(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    
    # Перед виведенням перевіримо, чи не згоріли якісь броні за 10 хвилин
    for booking in bookings:
        if booking.is_expired():
            with transaction.atomic():
                booking.status = 'expired'
                booking.save()
                if booking.seat.status == 'reserved':
                    booking.seat.status = 'free'
                    booking.seat.save()
                    
    return render(request, 'tickets/profile.html', {'bookings': bookings})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Автоматично логінимо після реєстрації
            return redirect('concert_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})