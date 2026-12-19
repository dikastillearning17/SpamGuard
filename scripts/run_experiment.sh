#!/usr/bin/env bash
# Pakai: bash scripts/run_experiment.sh <skenario 1|2|3> [run ke-N]
export MSYS_NO_PATHCONV=1
set -e; S=$1; R=${2:-1}; N=spamguard; D=experiments/results/s$S-run$R; rm -rf $D; mkdir -p $D
bash scripts/scenario.sh $S
kubectl -n $N port-forward svc/backend 8001:8001 >/dev/null & PF=$!
trap 'kill $PF ${TP:-} 2>/dev/null || true' EXIT; sleep 3
stat(){ for d in backend model-service; do echo "$d $(kubectl -n $N exec deploy/$d -- cat /sys/fs/cgroup/cpu.stat | grep -E 'nr_periods|nr_throttled|^throttled' | tr '\n' ' ')"; done; }
stat > $D/cpu_stat_before.txt; date '+%F %T' > $D/start.txt
( while true; do kubectl -n $N top pods --no-headers >> $D/top.txt; sleep 10; done ) & TP=$!
locust -f experiments/locustfile.py --host http://localhost:8001 --headless -u 100 -r 10 -t 3m --csv $D/locust || echo "Locust selesai dengan kode error (cek kolom Gagal)"
kill $TP; stat > $D/cpu_stat_after.txt
kubectl -n $N get pods > $D/pods.txt
kubectl -n $N describe pods | grep -E "^Name:|Restart Count|OOMKilled" > $D/describe.txt || true
date '+%F %T' > $D/end.txt
echo "Selesai: $D"
