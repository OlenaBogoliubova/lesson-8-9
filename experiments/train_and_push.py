import os
import shutil
import argparse
import pickle
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, log_loss

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--mlflow", default=os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    p.add_argument("--pushgateway", default=os.environ.get("PUSHGATEWAY_URL", "http://localhost:9091"))
    p.add_argument("--experiment", default="Iris_Classifier")
    return p.parse_args()

def main():
    args = parse_args()
    mlflow.set_tracking_uri(args.mlflow)
    client = MlflowClient(tracking_uri=args.mlflow)

  
    exp = client.get_experiment_by_name(args.experiment)
    if exp is None:
        exp_id = client.create_experiment(args.experiment)
    else:
        exp_id = exp.experiment_id

    X, y = load_iris(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    param_grid = [
        {"learning_rate": 0.001, "epochs": 200},
        {"learning_rate": 0.005, "epochs": 300},
        {"learning_rate": 0.01,  "epochs": 400},
    ]

    best_acc = -1.0
    best_run_id = None

    for params in param_grid:
        with mlflow.start_run(experiment_id=exp_id) as run:
            run_id = run.info.run_id
            print(f"[RUN {run_id}] params={params}")

            model = MLPClassifier(
                hidden_layer_sizes=(64, ),
                learning_rate_init=params["learning_rate"],
                max_iter=params["epochs"],
                random_state=42
            )
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            y_prob = model.predict_proba(X_test)

            acc = float(accuracy_score(y_test, y_pred))
            loss = float(log_loss(y_test, y_prob))

            
            mlflow.log_params(params)
            mlflow.log_metric("accuracy", acc)
            mlflow.log_metric("loss", loss)

           
            model_filename = f"model_{run_id}.pkl"
            with open(model_filename, "wb") as f:
                pickle.dump(model, f)
            mlflow.log_artifact(model_filename, artifact_path="model")

           
            registry = CollectorRegistry()
            g_acc = Gauge('mlflow_accuracy', 'MLflow run accuracy', ['run_id'], registry=registry)
            g_loss = Gauge('mlflow_loss', 'MLflow run loss', ['run_id'], registry=registry)
            g_acc.labels(run_id).set(acc)
            g_loss.labels(run_id).set(loss)
            try:
                push_to_gateway(args.pushgateway, job="mlflow_training", registry=registry, grouping_key={"run_id": run_id})
            except Exception as e:
                print(f"Warning: failed to push to PushGateway at {args.pushgateway}: {e}")

           
            if acc > best_acc:
                best_acc = acc
                best_run_id = run_id
                best_local_model = model_filename

   
    if best_run_id:
        dst = os.path.join(os.getcwd(), "best_model")
        if os.path.exists(dst):
            shutil.rmtree(dst)
        os.makedirs(dst, exist_ok=True)
        print(f"Downloading artifacts for best run {best_run_id} into {dst} ...")
        client.download_artifacts(best_run_id, artifact_path="model", dst_path=dst)
        print(f"✅ Best run {best_run_id} saved. accuracy={best_acc:.4f}")
    else:
        print("No runs found or no successful runs.")

if __name__ == "__main__":
    main()
