#!/usr/bin/env bash
# Pakai: bash scripts/scenario.sh 1|2|3
set -e
case "$1" in 1) m=1;; 2) m=2;; 3) m=4;; *) echo "Pakai: $0 1|2|3"; exit 1;; esac
r(){ kubectl -n spamguard set resources deployment/$1 --requests=cpu=$((100*m))m,memory=$(($2*m))Mi --limits=cpu=$((200*m))m,memory=$((2*$2*m))Mi; }
kubectl -n spamguard delete hpa backend-hpa --ignore-not-found
r backend 64; r model-service 128
for d in backend model-service; do kubectl -n spamguard scale deployment/$d --replicas=1; kubectl -n spamguard rollout status deployment/$d; done
