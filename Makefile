train: ; python model/train.py
up: ; docker compose up -d --build
down: ; docker compose down
k8s: ; kubectl apply -f k8s/00-namespace.yaml && kubectl apply -f k8s/
