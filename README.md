# SpamGuard — Pemeriksa SMS Spam

Streamlit (8501) → Backend FastAPI (8001) → Model Service FastAPI (8002), TF-IDF + Multinomial Naive Bayes.
Semua perintah dijalankan dari folder `spamguard`. Model sudah dilatih dan ada di `model/artifacts/`.

## Hasil model (data uji 229 SMS)
Label: 0 → Ham, 1 dan 2 → Spam. Data 1.143 baris, 1 duplikat dihapus, latih/uji 913/229, seed 42.

| Metrik | Hasil | Target |
|---|---|---|
| Accuracy | 95,2% | ≥94% ✅ |
| F1 Spam | 0,954 | ≥0,93 ✅ |
| Recall Spam | 1,000 | ≥0,95 ✅ |
| Precision Spam | 0,913 | ≥0,92 ❌ (sedikit di bawah) |

11 dari 114 pesan normal salah ditandai Spam; tidak ada spam yang lolos. 5-fold CV F1: 0,953 ± 0,005.

## Cara 1: Docker Compose (paling mudah)
1. Pasang dan jalankan Docker Desktop.
2. `docker compose up -d --build`
3. `docker compose ps` — tunggu `model-service` berstatus healthy.
4. Buka aplikasi http://localhost:8501, API http://localhost:8001/docs, MLflow http://localhost:5000, Prometheus http://localhost:9090
5. Berhenti: `docker compose down`

## Cara 2: Python langsung (Python 3.11/3.12)
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```
Buka tiga terminal (venv aktif di masing-masing):
```bash
uvicorn app.model_service.main:app --port 8002
uvicorn app.backend.main:app --port 8001
streamlit run app/frontend/app.py
```

## Training ulang dan MLflow
MLflow Compose harus aktif agar eksperimen muncul di http://localhost:5000:
```bash
export MLFLOW_TRACKING_URI=http://localhost:5000   # PowerShell: $env:MLFLOW_TRACKING_URI="http://localhost:5000"
python model/train.py
```
Tanpa variabel itu, hasil disimpan di `mlflow.db` (lihat: `mlflow ui --backend-store-uri sqlite:///mlflow.db`).
Setelah training ulang: `docker compose up -d --build`.

## Cara 3: Kubernetes (Minikube)
```bash
minikube start --cpus=4 --memory=6144
minikube addons enable metrics-server
minikube image build -t spamguard-model:v1 -f docker/model.Dockerfile .
minikube image build -t spamguard-backend:v1 -f docker/backend.Dockerfile .
minikube image build -t spamguard-frontend:v1 -f docker/frontend.Dockerfile .
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/
kubectl get pods -n spamguard -w
minikube service frontend -n spamguard
```
**Self-healing:** `kubectl delete pod -n spamguard -l app=backend`, lalu `kubectl get pods -n spamguard -w`.

**HPA:** `kubectl apply -f k8s/hpa/`, beri beban, pantau `kubectl get hpa -n spamguard -w`.

**Prometheus + Grafana (CPU, memori, throttling, latency, request, error):**
```bash
kubectl create configmap prometheus-config -n spamguard --from-file=prometheus.yml=monitoring/prometheus-k8s.yml
kubectl create configmap grafana-config -n spamguard --from-file=monitoring/grafana/datasource.yml --from-file=monitoring/grafana/dashboards.yml --from-file=monitoring/grafana/spamguard.json
kubectl apply -f k8s/monitoring/
minikube service grafana -n spamguard          # dashboard "SpamGuard" (login dimatikan, hanya untuk demo lokal)
kubectl port-forward -n spamguard svc/prometheus 9090:9090   # cek Status > Targets: 3 target UP
```

## Eksperimen otomatis dan laporan
```bash
for s in 1 2 3; do bash scripts/run_experiment.sh $s 1; done   # ulangi dengan run 2, 3 untuk melihat variasi
python scripts/summarize.py                                     # tabel hasil untuk laporan
```
Lalu isi `docs/experiment-report.md` (template berisi pertanyaan analisis CFS, OOM, cgroups/namespaces). Ambil tangkapan layar Grafana tiap skenario.

## Load test manual (tanpa skrip)
```bash
bash scripts/scenario.sh 1     # lalu 2, lalu 3
kubectl port-forward -n spamguard svc/backend 8001:8001          # terminal lain
locust -f experiments/locustfile.py --host http://localhost:8001 --headless -u 20 -r 2 -t 3m --csv experiments/results/scenario-1
kubectl top pods -n spamguard                                    # saat beban berjalan
kubectl exec -n spamguard deploy/backend -- cat /sys/fs/cgroup/cpu.stat   # throttling; ulangi untuk model-service
kubectl get pods -n spamguard                                    # restart / OOMKilled
```
Ganti nama CSV tiap skenario. Catat `cpu.stat` sebelum dan sesudah beban. `port-forward` bisa menjadi hambatan; jalankan ulang setelah ganti skenario dan sebutkan di laporan.

## Push image
```bash
docker login
docker tag spamguard-backend:v1 USER/spamguard-backend:v1
docker push USER/spamguard-backend:v1     # ulangi untuk model dan frontend
docker images                             # catat ukuran
```

## Masalah umum
- `ImagePullBackOff`: image belum dibangun di Minikube.
- Frontend tidak terhubung: cek `docker compose logs backend model-service`.
- Port terpakai: hentikan proses lain atau Cara 2 sebelum menjalankan Compose.

## Keterbatasan
Model hanya analisis awal dari pola dataset (SMS Indonesia, data sekitar 2016 untuk sebagian contoh). Pesan Ham tetap bisa berbahaya.
Sumber dan lisensi dataset wajib diverifikasi tim sebelum dipublikasikan.
