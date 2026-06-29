from locust import HttpUser, task, between

class TicketVisitor(HttpUser):
    # Пауза між запитами, щоб сервер міг "дихати"
    wait_time = between(0.1, 0.5)

    @task
    def book_specific_seat(self):
        # ID місця, яке ми тестуємо (заміни на ID з твоєї бази)
        seat_id = 152 
        
        headers = {
            "Referer": "http://54.205.214.74:8000/"
        }
        
        # Виконуємо POST-запит
        with self.client.post(f"/book/{seat_id}/", headers=headers, catch_response=True) as response:
            
            # Django зазвичай повертає 200 при успіху або 302 при редіректі
            if response.status_code in [200, 302]:
                # Перевіряємо, чи ми не потрапили на сторінку з помилкою
                if "booking_error" in response.url or "error" in response.text:
                    # Це означає, що запит пройшов, але бронювання відхилено (місце зайняте)
                    response.success("Місце зайняте (очікувано)")
                else:
                    response.success("Бронь успішна")
            
            elif response.status_code == 400:
                response.success("Помилка 400 (очікувана відмова)")
                
            else:
                response.failure(f"Помилка сервера: {response.status_code}")