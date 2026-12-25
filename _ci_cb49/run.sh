#!/usr/bin/env bash
# Temporary test of the CB49 Kubernetes labs (13-1, 13-2). Removed before merge.
set -euo pipefail
cd "$(dirname "$0")"
step(){ echo; echo "=================== $*"; }
mkdir -p bin; export PATH=$PWD/bin:$PATH
curl -sSfLo bin/kind https://github.com/kubernetes-sigs/kind/releases/download/v0.33.0/kind-linux-amd64; chmod +x bin/kind
curl -sSfLo bin/kubectl https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/kubectl; chmod +x bin/kubectl
curl -sSfL https://get.helm.sh/helm-v4.3.3-linux-amd64.tar.gz | tar xz -C bin --strip-components=1 linux-amd64/helm
kind version; kubectl version --client; helm version --short

step "13-1 create cluster"
kind create cluster --name obs
kubectl get nodes

step "13-1 install kube-prometheus-stack"
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install kps prometheus-community/kube-prometheus-stack --version 96.9.5 \
  --namespace monitoring --create-namespace -f k8s/kps-values.yaml --wait --timeout 10m
kubectl get pods -n monitoring
kubectl get svc -n monitoring

step "13-1 build and load the shop image"
docker build -q -t obs-lab-shop:1 ./app
kind load docker-image obs-lab-shop:1 --name obs

step "13-1 deploy the shop"
kubectl apply -f k8s/shop.yaml
kubectl rollout status deployment/shop deployment/inventory -n shop --timeout=180s
kubectl apply -f k8s/servicemonitor.yaml -f k8s/shop-rules.yaml
kubectl get servicemonitor,prometheusrule -n shop

kubectl port-forward -n monitoring svc/kps-kube-prometheus-stack-prometheus 9090:9090 >/dev/null 2>&1 &
kubectl port-forward -n monitoring svc/kps-grafana 3000:80 >/dev/null 2>&1 &
sleep 5
kubectl get svc -n monitoring -o name
echo "waiting for the shop targets"
for i in $(seq 1 30); do
  n=$(curl -s localhost:9090/api/v1/targets | jq '[.data.activeTargets[] | select(.labels.namespace=="shop" and .health=="up")] | length' || echo 0)
  echo "up shop targets: $n"; [ "$n" -ge 2 ] && break; sleep 10
done
curl -s localhost:9090/api/v1/targets | jq -c '.data.activeTargets[] | select(.labels.namespace=="shop") | {job: .labels.job, scrapePool, health, lastError}'
echo "all target pools:"; curl -s localhost:9090/api/v1/targets | jq -r '[.data.activeTargets[] | "\(.scrapePool) \(.health)"] | unique[]'
sleep 60
curl -s localhost:9090/api/v1/rules | jq -c '.data.groups[] | select(.name=="shop") | .rules[] | {name, health, lastError}'
curl -s localhost:9090/api/v1/query --data-urlencode 'query=service:shop_errors:ratio_rate5m' | jq -c '.data.result'
curl -s -u admin:admin localhost:3000/api/search?query=Kubernetes | jq -r '.[].title' | head -20
kubectl logs -n shop deploy/shop --tail=5

step "13-2 cert-manager"
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.22.0/cert-manager.yaml
kubectl wait --for=condition=Available deployment --all -n cert-manager --timeout=300s

step "13-2 OpenTelemetry Operator"
kubectl apply -f https://github.com/open-telemetry/opentelemetry-operator/releases/download/v0.165.0/opentelemetry-operator.yaml
kubectl wait --for=condition=Available deployment --all -n opentelemetry-operator-system --timeout=300s

step "13-2 collector and instrumentation"
for i in 1 2 3 4 5 6; do kubectl apply -f k8s/collector.yaml && break; echo "webhook not ready, retry"; sleep 10; done
kubectl apply -f k8s/instrumentation.yaml
sleep 20
kubectl get opentelemetrycollector,instrumentation -n shop
kubectl get pods,svc -n shop
kubectl rollout status deployment/otel-collector -n shop --timeout=180s

step "13-2 annotate the shop and inventory"
kubectl patch deployment shop inventory -n shop --type merge \
  -p '{"spec":{"template":{"metadata":{"annotations":{"instrumentation.opentelemetry.io/inject-python":"true"}}}}}'
kubectl rollout status deployment/shop deployment/inventory -n shop --timeout=300s
NEWPOD=$(kubectl get pod -n shop -l app=shop --field-selector=status.phase=Running -o jsonpath='{.items[-1:].metadata.name}')
echo "pod $NEWPOD"
kubectl get pod -n shop $NEWPOD -o jsonpath='{.spec.initContainers[*].name} {.spec.initContainers[*].image}{"\n"}'
kubectl get pod -n shop $NEWPOD -o jsonpath='{range .spec.containers[0].env[*]}{.name}={.value}{"\n"}{end}' | head -40
sleep 60
echo "---- app start-up lines"
kubectl logs -n shop $NEWPOD --tail=-1 | grep -v '"msg"' | head -30 || true
echo "---- python version in the agent"
kubectl exec -n shop $NEWPOD -- sh -c 'python -V; ls /otel-auto-instrumentation-python | head; ls /otel-auto-instrumentation-python/opentelemetry/instrumentation 2>/dev/null | head -50 | tr "\n" " "' || true
echo "---- collector previous crash"
kubectl logs -n shop deploy/otel-collector --previous --tail=30 || true
echo "---- collector"
kubectl logs -n shop deploy/otel-collector --tail=-1 > col.log || true
head -40 col.log
echo "spans: $(grep -c 'Span #' col.log || true)"
grep -E "k8s\.(pod|namespace|deployment|node)\.name|service\.name|Name +:" col.log | sort | uniq -c | sort -rn | head -20 || true
grep -iE "error|forbidden" col.log | head -5 || true
kubectl get clusterrole,clusterrolebinding | grep -i otel || true
echo DONE
