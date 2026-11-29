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
    (ROOT / "artifacts/independent_evaluation.json")
    .read_text(encoding="utf-8")
)

checksum = hashlib.sha256(model.read_bytes()).hexdigest()

with mlflow.start_run(run_name="Comercio-Asiste-Optimizado") as run:
    mlflow.log_metrics({
        "accuracy_regresion": report["accuracy_global"] / 100,
        "latencia_ms": report["latencia_media_ms"],
        "fugas": report["fugas_detectadas"]
    })

    mlflow.set_tags({
        "sha256": checksum,
        "entorno": "academico",
        "evaluacion": "regresion",
        "estado": "candidato_optimizado"
    })

    mlflow.log_artifact(str(model), "model")
    mlflow.log_artifact(str(ROOT / "app/engine.py"), "engine")
    mlflow.log_artifact(str(ROOT / "data/faq_comercios.json"), "data")
    mlflow.log_artifact(
        str(ROOT / "artifacts/independent_evaluation.json")
    )

    client = MlflowClient()
    name = "Comercio-Asiste-TFIDF"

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

    print("MODELO OPTIMIZADO REGISTRADO")
    print("Version:", version.version)
    print("Alias: candidate")
    print("Accuracy regresion:", report["accuracy_global"], "%")
    print("Fugas:", report["fugas_detectadas"])
    print("SHA256:", checksum)
