import json
import hashlib
import mlflow
from pathlib import Path
from mlflow import MlflowClient

ROOT = Path(__file__).resolve().parent.parent

uri = "sqlite:///" + (ROOT / "mlflow.db").as_posix()

mlflow.set_tracking_uri(uri)
mlflow.set_registry_uri(uri)
mlflow.set_experiment("Comercio-Asiste-Modelos")

model = ROOT / "models/faq_model.joblib"

report = json.loads(
    (ROOT / "artifacts/optimization.json")
    .read_text(encoding="utf-8")
)

best = report["best_candidate"]
checksum = hashlib.sha256(model.read_bytes()).hexdigest()

with mlflow.start_run(run_name="Comercio-Asiste-TFIDF") as run:

    mlflow.log_params({
        "analyzer": best["analyzer"],
        "ngram_range": str(best["ngram_range"]),
        "threshold": best["threshold"]
    })

    mlflow.log_metrics({
        "accuracy_cv": best["accuracy"],
        "f1_cv": best["f1"]
    })

    mlflow.set_tag("sha256", checksum)
    mlflow.set_tag("entorno", "academico")
    mlflow.set_tag("estado", "candidato")

    mlflow.log_artifact(str(model), "model")
    mlflow.log_artifact(
        str(ROOT / "artifacts/optimization.json")
    )

    client = MlflowClient()
    name = "Comercio-Asiste-TFIDF"

    if not client.search_registered_models(
        filter_string=f"name = '{name}'"
    ):
        client.create_registered_model(name)

    version = client.create_model_version(
        name=name,
        source=mlflow.get_artifact_uri("model"),
        run_id=run.info.run_id
    )

    client.set_model_version_tag(
        name, version.version, "sha256", checksum
    )

    client.set_registered_model_alias(
        name, "candidate", version.version
    )

    print("=" * 50)
    print("MODELO REGISTRADO CORRECTAMENTE")
    print("Modelo:", name)
    print("Version:", version.version)
    print("Alias: candidate")
    print("SHA256:", checksum)
    print("Accuracy CV:", best["accuracy"])
    print("F1-score CV:", best["f1"])
    print("=" * 50)
