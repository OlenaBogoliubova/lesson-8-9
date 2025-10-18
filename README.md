# mlops-experiments — README (локальний POC)

Коротко: цей репозиторій містить ArgoCD Application-маніфести (MinIO, PostgreSQL, PushGateway, MLflow) та приклад скрипта `train_and_push.py`, який логуватиме runs у MLflow і пушитиме метрики в PushGateway.

## Структура
(дивись в корені)

## Кроки локального запуску (коротко)
1. Впевнись, що Docker Desktop + WSL2 працюють.
2. Встанови minikube, kubectl, helm, argocd (CLI необов'язково).
3. Старт minikube:
   ```bash
   minikube start --driver=docker --cpus=4 --memory=8192

![Grafana dashboard](images/Grafana.png)
![Prometheus dashboard](images/Prometheus.png)

