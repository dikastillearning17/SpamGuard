# Laporan Eksperimen SpamGuard

Isi semua `[ ... ]` dari hasil nyata. Jangan menulis angka perkiraan.

## 1. Identitas eksperimen
- Tanggal: [ ] | Commit kode: [`git rev-parse HEAD`] | Dataset: `dataset/raw/sms_indonesia.csv` (SHA-256 ada di MLflow)
- Mesin: CPU [ ], RAM [ ], OS [ ] | Docker [ ] | Minikube [ ] (`--cpus=4 --memory=6144`) | Kubernetes [ ] | Locust [ ]
- Image: spamguard-model:v1, spamguard-backend:v1, spamguard-frontend:v1, ukuran: [`docker images`]
- Beban Locust: 20 user, spawn 2/detik, 3 menit, ke `/api/analyze` backend, replica 1 (identik untuk semua skenario)
- Jumlah pengulangan per skenario: [ ]

## 2. Model
Isi dari `model/artifacts/report.json` / MLflow: accuracy, precision, recall, F1 Spam, confusion matrix, perbandingan dengan target proposal, dan keterbatasan (dataset ±1.142 SMS, sebagian bertema operator seluler 2015–2016).

## 3. Hasil resource (tempel keluaran `python scripts/summarize.py`)
| Metrik | Skenario 1 | Skenario 2 | Skenario 3 (opsional) |
|---|---:|---:|---:|
| p95 / p99 latency | [ ] | [ ] | [ ] |
| Throughput (req/s) | [ ] | [ ] | [ ] |
| CPU & memori backend / model | [ ] | [ ] | [ ] |
| CPU throttling | [ ] | [ ] | [ ] |
| OOM / restart | [ ] | [ ] | [ ] |

Sertakan tangkapan layar Grafana tiap skenario. Bila tidak ada OOM, tulis "tidak terjadi pada beban dan durasi pengujian ini".
Bandingkan: apakah 1→2 menurunkan p95/p99 dan menaikkan throughput lebih besar daripada 2→3 (hipotesis proposal)? Jelaskan juga bila hasilnya tidak sesuai.

## 4. Analisis konsep Sistem Operasi
**4.1 CFS dan CPU throttling.** CFS menjadwalkan proses lewat cgroups. `requests` menentukan bobot saat CPU diperebutkan, `limits` menjadi kuota waktu per periode (biasanya 100 ms); kuota habis → proses ditahan sampai periode berikutnya.
Tuliskan: rasio throttling tiap skenario (panel "Rasio CPU throttling" atau `nr_throttled/nr_periods` dari `cpu.stat`), lalu apakah throttling tinggi berbarengan dengan p95/p99 tinggi. [analisis]

**4.2 Memori dan OOM killer.** Memory limit adalah batas cgroup; bila terlampaui dan tidak dapat direklamasi, kernel dapat menjalankan OOM killer dan Kubernetes menandai `OOMKilled`.
Tuliskan: memori maksimum model-service (berisi vocabulary TF-IDF + model) dan backend dibandingkan limit; ada atau tidak restart/`OOMKilled` (`pods.txt`, `describe.txt`). [analisis]

**4.3 cgroups dan namespaces.** cgroups membatasi dan mengukur CPU/memori tiap container; namespaces memisahkan pandangan proses, jaringan, dan filesystem. Utilisasi HPA dihitung terhadap CPU *requests*.
Tuliskan: bukti isolasi (metrik terpisah per container di Grafana, `kubectl exec ... cat /sys/fs/cgroup/cpu.max`, `ps` di dalam container hanya melihat prosesnya sendiri), dan perilaku HPA saat beban naik (`kubectl get hpa -w`). [analisis]

## 5. Demonstrasi lain
Self-healing (waktu pemulihan Pod): [ ] | HPA (replica maksimum, waktu scale-up): [ ]

## 6. Anomali, keterbatasan, kesimpulan
[ port-forward ikut menjadi perantara beban; Locust dan Minikube berbagi satu laptop; dst. ]
