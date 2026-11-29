import json
import mlflow
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

mlflow.set_tracking_uri(
    "sqlite:///" + (ROOT / "mlflow.db").as_posix()
)

mlflow.set_experiment("Comercio-Asiste-Optimizacion")

report = json.loads(
    (ROOT / "artifacts/optimization.json")
    .read_text(encoding="utf-8")
)

best = report["best_candidate"]

for i, result in enumerate(report["results"], 1):

    with mlflow.start_run(run_name=f"TFIDF-{i:02d}"):

        mlflow.log_params({
            "analyzer": result["analyzer"],
            "ngram_range": str(result["ngram_range"]),
            "threshold": result["threshold"],
            "cv_folds": 4,
            "random_state": 42
        })

        mlflow.log_metrics({
            "accuracy": result["accuracy"],
            "f1_score": result["f1"],
            "escalamientos": result["escalamientos"]
        })

        mlflow.set_tags({
            "proyecto": "Comercio Asiste",
            "fase": "III",
            "tipo_modelo": "TF-IDF",
            "dataset": "FAQ sintetica",
            "seleccionado": str(result == best).lower()
        })

        if result == best:
            mlflow.log_artifact(
                str(ROOT / "artifacts/optimization.json")
            )
            mlflow.log_artifact(
                str(ROOT / "artifacts/evaluation.json")
            )

        print(
            f"Experimento {i:02d} registrado | "
            f"F1={result['f1']}"
        )

print("\nREGISTRO MLFLOW COMPLETADO")
print("Experimentos registrados:", len(report["results"]))
print("Base de seguimiento: mlflow.db")
