# Task 3.1 — OpenTelemetry и Jaeger в Minikube

Сервис заказов (`service-a`) вызывает сервис расчёта цены (`service-b`). Оба отдают трейсы по OTLP в Jaeger. Конфигурации Jaeger взяты из репозитория Практикума.

## Запуск

Из каталога `Task3`:

```bash
minikube start --addons=ingress

kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.3/cert-manager.yaml
kubectl -n cert-manager wait --for=condition=Available deployment --all --timeout=180s

kubectl create namespace observability
kubectl create -f https://github.com/jaegertracing/jaeger-operator/releases/download/v1.51.0/jaeger-operator.yaml -n observability
# Образ gcr.io/kubebuilder/kube-rbac-proxy:v0.13.1 больше не находится, подменяем:
kubectl -n observability set image deployment/jaeger-operator kube-rbac-proxy=quay.io/brancz/kube-rbac-proxy:v0.13.1
kubectl -n observability rollout status deployment/jaeger-operator --timeout=180s

kubectl apply -f k8s/jaeger-instance.yaml
# Если operator не создал pod (на этом стенде Kubernetes 1.37 + operator 1.51),
# поднимите all-in-one с теми же именами сервисов:
# kubectl apply -f k8s/jaeger-all-in-one.yaml
# kubectl rollout status deployment/simplest --timeout=120s

minikube image build -t service-a:latest services/service-a/
minikube image build -t service-b:latest services/service-b/
kubectl apply -f k8s/services.yaml
kubectl rollout status deployment/service-a --timeout=120s
kubectl rollout status deployment/service-b --timeout=120s
```

## Проверка

```bash
kubectl exec -it "$(kubectl get pods -l app=service-a -o jsonpath='{.items[0].metadata.name}')" -- wget -qO- http://service-a:8080
kubectl port-forward svc/simplest-query 16686:16686
```

Открыть http://localhost:16686, сервис `orders`, найти трейс с вызовом `price-calculation`. Скриншот лежит в `jaeger-trace.png`.
