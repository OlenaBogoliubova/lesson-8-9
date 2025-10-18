MLOps Experiments

1. Запуск тренування та відправлення метрик

Запуск `train_and_push.py`

Скрипт тренує модель і надсилає метрики до **Prometheus Pushgateway**.

python3 model/train_and_push.py

При запуску MLflow автоматично логуватиме метрики та артефакти (accuracy, loss, параметри);
метрики тренування будуть відправлені у Pushgateway для моніторингу в Grafana.

2. Перевірка стану MLflow і Pushgateway у кластері

kubectl get pods -n mlflow
kubectl get pods -n monitoring

Очікувані поди:
mlflow-server-xxxxx — має статус Running
pushgateway-xxxxx — має статус Running

Також можна перевірити сервіси:

kubectl get svc -n mlflow
kubectl get svc -n monitoring

3. Port-forward для локального доступу
Щоб відкрити веб-інтерфейси на локальній машині:

kubectl port-forward svc/mlflow 5000:5000 -n mlflow
Після цього інтерфейс буде доступний за адресою:
http://localhost:5000

kubectl port-forward svc/pushgateway 9091:9091 -n monitoring
Доступ:
http://localhost:9091

kubectl port-forward svc/grafana 3000:3000 -n monitoring
Доступ:
http://localhost:3000

4. Перегляд результатів

У вкладці “Experiments” можна побачити всі запуски (runs) та ключові метрики, наприклад accuracy, loss, learning_rate тощо.

У Grafana доступні панелі для моніторингу продуктивності моделей у реальному часі.
Приклад дашборду:

![Grafana dashboard](images/Grafana.png)
![Prometheus dashboard](images/Prometheus.png)

5. Типові перевірки
Перевірка, чи надходять метрики у Pushgateway:
curl http://localhost:9091/metrics

Перевірка з’єднання Prometheus із Pushgateway:
У веб-інтерфейсі Prometheus (порт 9090):
pushgateway_job_last_push_time_seconds



