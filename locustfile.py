import random
from locust import HttpUser, task, between

SAMPLE_MESSAGES = [
    "Selamat! Anda memenangkan hadiah undian 50 juta rupiah. Klik link berikut sekarang!",
    "Halo, rapat proyek kita hari ini jadi jam 2 siang di ruang meeting ya.",
    "PROMO TERBATAS! Pinjaman online cepat cair tanpa syarat, bunga 0%!",
    "Tolong kirimkan laporan keuangan bulan ini sebelum jam 5 sore.",
    "Gratis kuota internet 100GB khusus nomor Anda, balas YA untuk aktivasi.",
    "Terima kasih atas pesanan Anda. Paket sedang dalam perjalanan menuju alamat tujuan."
]

class SpamGuardUser(HttpUser):
    wait_time = between(0.5, 2.0)

    @task(5)
    def predict_spam(self):
        payload = {"text": random.choice(SAMPLE_MESSAGES)}
        with self.client.post("/predict", json=payload, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"HTTP {response.status_code}: {response.text}")

    @task(1)
    def health_check(self):
        self.client.get("/health")
