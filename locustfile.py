from locust import HttpUser, task, between

class TicketVisitor(HttpUser):
    wait_time = between(0.1, 0.5)

    @task
    def book_specific_seat(self):
        headers = {
            "X-CSRFToken": "test-token-if-needed",
            "Referer": "http://127.0.0.1:8000/"
        }
        
        with self.client.post("/book/1/", headers=headers, catch_response=True) as response:
            
            if response.status_code in [200, 302]:
                
                if "booking_error" in response.url:
                    response.failure("Місце вже заброньовано (коректна відмова)")
                else:
                    response.success()
            else:
                response.failure(f"Помилка сервера: {response.status_code}")