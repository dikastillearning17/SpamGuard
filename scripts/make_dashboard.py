"""Membuat monitoring/grafana/spamguard.json (jalankan ulang bila panel diubah)."""
import json
C = 'namespace="spamguard",container=~"backend|model-service"'
P = [
 ("Request/detik", 'sum(rate(backend_requests_total[1m]))', "backend"),
 ("Latency p95 backend (detik)", 'histogram_quantile(0.95,sum(rate(backend_request_seconds_bucket[1m]))by(le))', "p95"),
 ("Latency p99 backend (detik)", 'histogram_quantile(0.99,sum(rate(backend_request_seconds_bucket[1m]))by(le))', "p99"),
 ("Error/detik", 'sum(rate(backend_errors_total[1m]))', "backend"),
 ("CPU (core)", f'sum(rate(container_cpu_usage_seconds_total{{{C}}}[1m]))by(container)', "{{container}}"),
 ("Memori working set (byte)", f'sum(container_memory_working_set_bytes{{{C}}})by(container)', "{{container}}"),
 ("Rasio CPU throttling", f'sum(rate(container_cpu_cfs_throttled_periods_total{{{C}}}[1m]))by(container)/sum(rate(container_cpu_cfs_periods_total{{{C}}}[1m]))by(container)', "{{container}}"),
 ("Jumlah pod backend", 'count(container_memory_working_set_bytes{namespace="spamguard",container="backend"})', "pod"),
]
panels = [{"id": i+1, "type": "timeseries", "title": t, "gridPos": {"x": 12*(i % 2), "y": 8*(i//2), "w": 12, "h": 8},
           "datasource": {"type": "prometheus", "uid": "prom"},
           "targets": [{"refId": "A", "expr": e, "legendFormat": l}]} for i, (t, e, l) in enumerate(P)]
json.dump({"uid": "spamguard", "title": "SpamGuard", "schemaVersion": 39, "refresh": "5s",
           "time": {"from": "now-15m", "to": "now"}, "panels": panels},
          open("monitoring/grafana/spamguard.json", "w"), indent=1)
