from locust import HttpUser, task, between

class TicketVisitor(HttpUser):
    # Імітуємо невелику затримку між запитами користувачів від 0.1 до 0.5 секунди
    wait_time = between(0.1, 0.5)

    @task
    def book_specific_seat(self):
        # Припускаємо, що ми тестуємо місце з ID=1
        # Надсилаємо POST-запит на бронювання місця, обов'язково передаючи CSRF-заглушку
        # Оскільки в нас увімкнена вбудована авторизація, ми симулюємо сесію адміна
        headers = {
            "X-CSRFToken": "test-token-if-needed",
            "Referer": "http://127.0.0.1:8000/"
        }
        
        # Шлемо запит на бронювання місця з ID=1
        with self.client.post("/book/1/", headers=headers, catch_response=True) as response:
            # Якщо Django повернув редірект (302) або успіх — це перша успішна бронь
            if response.status_code in [200, 302]:
                # Перевіряємо, чи ми не потрапили на сторінку помилки бронювання
                if "booking_error" in response.url:
                    response.failure("Місце вже заброньовано (коректна відмова)")
                else:
                    response.success()
            else:
                response.failure(f"Помилка сервера: {response.status_code}")