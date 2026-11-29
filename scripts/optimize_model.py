import json
from pathlib import Path
from itertools import product
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parent.parent

entries = json.loads(
    (ROOT / "data/faq_comercios.json").read_text(encoding="utf-8")
)

X = []
y = []

for entry in entries:
    for question in entry["preguntas"]:
        X.append(question)
        y.append(entry["tema"])

configs = [
    ("char_wb", (2, 4)),
    ("char_wb", (2, 5)),
    ("char_wb", (3, 5)),
    ("char_wb", (3, 6)),
    ("char", (2, 4)),
    ("char", (3, 5)),
    ("word", (1, 2))
]

thresholds = [0.10, 0.15, 0.20, 0.24, 0.30]

cv = StratifiedKFold(
    n_splits=4, shuffle=True, random_state=42
)

results = []

for config, threshold in product(configs, thresholds):
    analyzer, ngrams = config
    expected = []
    predicted = []

    for train_idx, test_idx in cv.split(X, y):
        vectorizer = TfidfVectorizer(
            analyzer=analyzer,
            ngram_range=ngrams,
            strip_accents="unicode",
            lowercase=True
        )

        matrix = vectorizer.fit_transform(
            [X[i] for i in train_idx]
        )

        queries = vectorizer.transform(
            [X[i] for i in test_idx]
        )

        similarities = cosine_similarity(
            queries, matrix
        )

        for pos, i in enumerate(test_idx):
            scores = similarities[pos]
            best = int(scores.argmax())
            score = float(scores[best])

            prediction = (
                y[train_idx[best]]
                if score >= threshold
                else "escalar"
            )

            expected.append(y[i])
            predicted.append(prediction)

    results.append({
        "analyzer": analyzer,
        "ngram_range": list(ngrams),
        "threshold": threshold,
        "accuracy": round(
            accuracy_score(expected, predicted), 4
        ),
        "f1": round(
            f1_score(
                expected, predicted,
                labels=sorted(set(y)),
                average="macro",
                zero_division=0
            ), 4
        ),
        "escalamientos": predicted.count("escalar")
    })

results.sort(
    key=lambda r: (r["f1"], r["accuracy"]),
    reverse=True
)

baseline = next(
    r for r in results
    if r["analyzer"] == "char_wb"
    and r["ngram_range"] == [3, 5]
    and r["threshold"] == 0.24
)

best = results[0]

improvement = round(
    (best["f1"] - baseline["f1"]) * 100, 2
)

report = {
    "configuraciones_evaluadas": len(results),
    "baseline": baseline,
    "best_candidate": best,
    "mejora_f1_puntos_porcentuales": improvement,
    "results": results
}

output = ROOT / "artifacts"
output.mkdir(exist_ok=True)

(output / "optimization.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("=" * 55)
print("OPTIMIZACION AUTOMATIZADA TF-IDF")
print("=" * 55)
print("Configuraciones evaluadas:", len(results))

print("\nTOP 5 CONFIGURACIONES")
for i, result in enumerate(results[:5], 1):
    print(i, result)

print("\nMODELO ORIGINAL")
print(json.dumps(baseline, indent=2))

print("\nMEJOR CANDIDATO")
print(json.dumps(best, indent=2))

print("\nMejora F1 (puntos porcentuales):", improvement)
print("Reporte: artifacts/optimization.json")
print("OPTIMIZACION COMPLETADA")
