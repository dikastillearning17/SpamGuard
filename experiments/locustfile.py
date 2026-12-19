from locust import HttpUser, task, between

class SpamGuardUser(HttpUser):
    wait_time = between(0.2, 1.0)

    @task
    def analyze(self):
        self.client.post("/api/analyze", json={"text": "Selamat Anda mendapatkan hadiah, segera klik tautan untuk klaim"})
