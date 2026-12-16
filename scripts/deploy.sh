set -e

SCENARIO=${1:-"s2"}

echo "=== Applying Service ==="
kubectl apply -f k8s/service.yaml

if [ "$SCENARIO" == "s1" ]; then
    echo "=== Deploying Skenario 1 (Under-Provisioned / Ketat) ==="
    kubectl apply -f k8s/s1-low.yaml
elif [ "$SCENARIO" == "s2" ]; then
    echo "=== Deploying Skenario 2 (Balanced / Optimal) ==="
    kubectl apply -f k8s/s2-medium.yaml
elif [ "$SCENARIO" == "s3" ]; then
    echo "=== Deploying Skenario 3 (Over-Provisioned / Longgar) ==="
    kubectl apply -f k8s/s3-high.yaml
else
    echo "Skenario tidak dikenal. Gunakan: s1, s2, atau s3"
    exit 1
fi

kubectl rollout status deployment/spamguard
echo "=== Deployment Selesai! ==="
