.PHONY: monitoring-install deploy-s1 deploy-s2 deploy-s3 load-test k8s-clean

SCENARIO ?= s2
HOST ?= http://localhost:30080
USERS ?= 100
SPAWN_RATE ?= 10
DURATION ?= 3m

# 1. Instal Prometheus & Grafana
monitoring-install:
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
	helm repo update
	helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \
		--namespace monitoring --create-namespace

# 2. Deploy masing-masing skenario
deploy-s1:
	bash scripts/deploy.sh s1

deploy-s2:
	bash scripts/deploy.sh s2

deploy-s3:
	bash scripts/deploy.sh s3

# 3. Jalankan Load Test Locust
load-test:
	mkdir -p docs/results
	locust -f locustfile.py \
		--headless \
		--host=$(HOST) \
		-u $(USERS) -r $(SPAWN_RATE) -t $(DURATION) \
		--csv=docs/results/$(SCENARIO) \
		--html=docs/results/$(SCENARIO)_report.html

# 4. Hapus deployment
k8s-clean:
	kubectl delete -f k8s/ --ignore-not-found=true
