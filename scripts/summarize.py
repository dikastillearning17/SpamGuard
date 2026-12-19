"""Ringkas experiments/results/* menjadi tabel Markdown untuk laporan."""
import csv, glob, os, re

def top(path):
    cpu, mem = {}, {}
    for line in open(path):
        p = line.split()
        if len(p) == 3:
            k = "backend" if p[0].startswith("backend") else "model" if p[0].startswith("model") else None
            if k and p[1].endswith("m") and p[2].endswith("Mi"):
                cpu[k] = max(cpu.get(k, 0), int(p[1][:-1])); mem[k] = max(mem.get(k, 0), int(p[2][:-2]))
    return cpu, mem

def throttle(d, svc):
    def read(f):
        for line in open(f"{d}/{f}"):
            if line.startswith(svc):
                return {k: int(v) for k, v in re.findall(r"(nr_periods|nr_throttled) (\d+)", line)}
    b, a = read("cpu_stat_before.txt"), read("cpu_stat_after.txt")
    n = a["nr_periods"] - b["nr_periods"]
    return f"{(a['nr_throttled'] - b['nr_throttled']) / n:.1%}" if n else "-"

print("| Run | p95 (ms) | p99 (ms) | Req/s | Gagal | CPU maks backend/model (m) | Mem maks backend/model (Mi) | Throttle backend/model |")
print("|---|---:|---:|---:|---:|---|---|---|")
for d in sorted(glob.glob("experiments/results/s*-run*")):
    r = next(x for x in csv.DictReader(open(f"{d}/locust_stats.csv")) if x["Name"] == "Aggregated")
    c, m = top(f"{d}/top.txt")
    print(f"| {os.path.basename(d)} | {r['95%']} | {r['99%']} | {float(r['Requests/s']):.1f} | {r['Failure Count']} | "
          f"{c.get('backend')}/{c.get('model')} | {m.get('backend')}/{m.get('model')} | {throttle(d,'backend')}/{throttle(d,'model-service')} |")
