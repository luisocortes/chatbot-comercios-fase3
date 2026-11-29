import json
import time
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import accuracy_score, precision_score
from sklearn.metrics import recall_score, f1_score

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

configs = {
    "A_word_unigram": {
        "analyzer": "word",
        "ngram_range": (1, 1)
    },
    "B_word_bigram": {
        "analyzer": "word",
        "ngram_range": (1, 2)
    },
    "C_char_baseline": {
        "analyzer": "char_wb",
        "ngram_range": (3, 5)
    }
}

cv = StratifiedKFold(
    n_splits=4, shuffle=True, random_state=42
)

results = []

for name, config in configs.items():
    expected = []
    predicted = []
    durations = []
    scores_all = []

    for train_idx, test_idx in cv.split(X, y):
        vectorizer = TfidfVectorizer(
            **config,
            strip_accents="unicode",
            lowercase=True
        )

        matrix = vectorizer.fit_transform(
            [X[i] for i in train_idx]
        )

        for i in test_idx:
            start = time.perf_counter()

            query = vectorizer.transform([X[i]])
            scores = cosine_similarity(query, matrix)[0]
            best = int(scores.argmax())
            score = float(scores[best])

            prediction = (
                y[train_idx[best]]
                if score >= 0.24
                else "escalar"
            )

            durations.append(
                (time.perf_counter() - start) * 1000
            )
            expected.append(y[i])
            predicted.append(prediction)
            scores_all.append(score)

    result = {
        "modelo": name,
        "accuracy": round(
            accuracy_score(expected, predicted), 4
        ),
        "precision": round(
            precision_score(
                expected, predicted,
                labels=sorted(set(y)),
                average="macro", zero_division=0
            ), 4
        ),
        "recall": round(
            recall_score(
                expected, predicted,
                labels=sorted(set(y)),
                average="macro", zero_division=0
            ), 4
        ),
        "f1": round(
            f1_score(
                expected, predicted,
                labels=sorted(set(y)),
                average="macro", zero_division=0
            ), 4
        ),
        "escalamientos": predicted.count("escalar"),
        "latencia_media_ms": round(
            sum(durations) / len(durations), 4
        ),
        "consultas_evaluadas": len(expected)
    }

    results.append(result)

    print("\nMODELO:", name)
    for key, value in result.items():
        if key != "modelo":
            print(f"  {key}: {value}")

best = max(
    results,
    key=lambda r: (
        r["f1"],
        r["accuracy"],
        r["modelo"] == "C_char_baseline"
    )
)

output = ROOT / "artifacts"
output.mkdir(exist_ok=True)

report = {
    "metodo": "StratifiedKFold",
    "folds": 4,
    "random_state": 42,
    "threshold": 0.24,
    "results": results,
    "best_candidate": best
}

(output / "evaluation.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("\nMEJOR CANDIDATO:", best["modelo"])
print("F1-SCORE:", best["f1"])
print("Reporte: artifacts/evaluation.json")
print("EVALUACION COMPLETADA")
