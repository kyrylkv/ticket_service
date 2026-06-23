from django.urls import path
from . import views

urlpatterns = [
    path('', views.concert_list, name='concert_list'),  # Головна сторінка (каталог)
    path('concert/<int:concert_id>/', views.concert_detail, name='concert_detail'),  # Сторінка концерту
    path('book/<int:seat_id>/', views.book_seat, name='book_seat'),
    path('pay/<int:booking_id>/', views.pay_booking, name='pay_booking'),
    path('profile/', views.user_profile, name='user_profile'),
    path('register/', views.register, name='register')
]