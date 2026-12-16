# Laporan Eksperimen Resource Management & Analisis OS: SpamGuard

## 1. Metodologi Pengujian
* **Infrastruktur:** Kubernetes `[ISI: Minikube/Kind/lainnya, versi, spesifikasi node]`
* **Monitoring:** Prometheus, Grafana, cAdvisor, kube-state-metrics
* **Beban (Locust):** 100 concurrent users, spawn rate 10 user/detik, durasi 3 menit per skenario
* **Kontrol:** jumlah replica `[ISI]`, image dan data uji sama di semua skenario

## 2. Hasil Profiling Awal (Baseline)
Aplikasi dijalankan tanpa `limits` dengan `[ISI]` users.

* **CPU:** rata-rata `[ISI]` m, puncak `[ISI]` m
* **Memori:** rata-rata `[ISI]` MiB, puncak `[ISI]` MiB

## 3. Konfigurasi Skenario

| Resource | Low | Medium | High |
| :--- | :---: | :---: | :---: |
| CPU request / limit | `[ISI]` / 100m | 250m / 500m | `[ISI]` / 2000m |
| Memory request / limit | `[ISI]` / 192Mi | 256Mi / 512Mi | `[ISI]` / 2Gi |

## 4. Hasil Load Test

| Metrik | Low | Medium | High |
| :--- | :---: | :---: | :---: |
| Throughput (req/s) | `[ISI]` | `[ISI]` | `[ISI]` |
| Request gagal (%) | `[ISI]` | `[ISI]` | `[ISI]` |
| Latency rata-rata (ms) | `[ISI]` | `[ISI]` | `[ISI]` |
| Latency P95 (ms) | `[ISI]` | `[ISI]` | `[ISI]` |
| Latency P99 (ms) | `[ISI]` | `[ISI]` | `[ISI]` |
| CPU rata-rata / puncak (m) | `[ISI]` | `[ISI]` | `[ISI]` |
| Memori puncak (MiB) | `[ISI]` | `[ISI]` | `[ISI]` |
| CPU throttling (%) | `[ISI]` | `[ISI]` | `[ISI]` |
| Kejadian OOMKilled | `[ISI]` | `[ISI]` | `[ISI]` |

CPU throttling dihitung sebagai persentase periode CFS yang terkena throttling:

```promql
100 * sum(rate(container_cpu_cfs_throttled_periods_total{container="spamguard"}[1m]))
    / sum(rate(container_cpu_cfs_periods_total{container="spamguard"}[1m]))
```

## 5. Analisis Sistem Operasi

### A. CFS dan cgroups
CPU limit diterapkan Linux melalui cgroups sebagai kuota waktu CPU per periode (default 100 ms):

* **cgroup v1:** `cpu.cfs_quota_us` dan `cpu.cfs_period_us`
* **cgroup v2:** `cpu.max`

Limit 100m berarti kuota 10 ms per 100 ms, sedangkan 500m berarti 50 ms per 100 ms. CPU request dipakai untuk penempatan Pod dan menentukan bobot CPU saat terjadi perebutan.

### B. Dampak Throttling terhadap Latency
Sebagai ilustrasi, satu request membutuhkan 25 ms waktu CPU, berjalan single-thread, tanpa request lain:

* **100m:** berjalan 10 ms, menunggu 90 ms, berjalan 10 ms, menunggu 90 ms, lalu 5 ms. Total sekitar 205 ms jika mulai di awal periode.
* **500m:** dapat selesai dalam satu periode jika kuotanya masih cukup.

Pada beban tinggi, semua request dalam satu container berbagi kuota yang sama, sehingga throttling tetap bisa terjadi pada 500m.

### C. OOM Killer
Memory limit diterapkan melalui `memory.limit_in_bytes` (v1) atau `memory.max` (v2). Jika batas terlampaui dan kernel tidak bisa membebaskan cukup memori, OOM Killer menghentikan proses. Di Kubernetes biasanya tampak sebagai `OOMKilled` dengan exit code 137.

## 6. Kesimpulan dan Rekomendasi
Konfigurasi yang direkomendasikan adalah `[ISI]`, karena `[ISI: berdasarkan latency, throughput, error, throttling, dan OOM]`.
