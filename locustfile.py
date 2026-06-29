from locust import HttpUser, task, between

class TicketVisitor(HttpUser):
    # Пауза між запитами, щоб сервер міг "дихати"
    wait_time = between(0.1, 0.5)

    @task
    def book_specific_seat(self):
        # ID місця
        seat_id = 152 
        
        headers = {
            "Referer": "http://54.205.214.74:8000/"
        }
        
        # Виконуємо POST-запит
        with self.client.post(f"/book/{seat_id}/", headers=headers, catch_response=True) as response:
            
            if response.status_code in [200, 302]:
                if "booking_error" in response.url or "error" in response.text:
                    # У нових версіях success() викликається порожнім
                    response.success() 
                else:
                    response.success()
            
            elif response.status_code == 400:
                response.success()
                
            else:
                response.failure(f"Помилка сервера: {response.status_code}")