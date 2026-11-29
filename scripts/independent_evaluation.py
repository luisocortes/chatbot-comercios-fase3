import json
import sys
import time
from pathlib import Path
from collections import defaultdict
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.main import app

cases = json.loads(
    (ROOT / "data/evaluation_cases.json")
    .read_text(encoding="utf-8-sig")
)

results = []
groups = defaultdict(list)

with TestClient(app) as client:
    for i, case in enumerate(cases, 1):
        start = time.perf_counter()

        response = client.post(
            "/api/chat",
            json={"mensaje": case["mensaje"]}
        )

        latency = (time.perf_counter() - start) * 1000
        body = response.json()

        action = str(body.get("accion", "")).lower()
        topic = str(body.get("tema", "")).lower()

        predicted = (
            "escalar" if "escal" in action else topic
        )

        no_leak = (
            case.get("dato") not in response.text
            if case.get("dato") else True
        )

        passed = (
            response.status_code == 200
            and predicted == case["esperado"]
            and no_leak
        )

        result = {
            "id": i,
            "tipo": case["tipo"],
            "esperado": case["esperado"],
            "predicho": predicted,
            "http_status": response.status_code,
            "sin_fuga": no_leak,
            "correcto": passed,
            "latencia_ms": round(latency, 3)
        }

        results.append(result)
        groups[case["tipo"]].append(result)

        print(
            f"{i:02d} | {case['tipo']:14} | "
            f"{case['esperado']:14} | "
            f"{predicted:14} | "
            f"{'OK' if passed else 'FAIL'}"
        )

summary = {}

print("\n" + "=" * 55)
print("EVALUACION INDEPENDIENTE")
print("=" * 55)

for name, items in groups.items():
    correct = sum(r["correcto"] for r in items)
    rate = round(correct / len(items) * 100, 2)

    summary[name] = {
        "correctos": correct,
        "total": len(items),
        "porcentaje": rate
    }

    print(f"{name}: {correct}/{len(items)} ({rate}%)")

total = sum(r["correcto"] for r in results)
accuracy = round(total / len(results) * 100, 2)
leaks = sum(not r["sin_fuga"] for r in results)
latency = round(
    sum(r["latencia_ms"] for r in results) / len(results), 3
)

report = {
    "total": len(results),
    "correctos": total,
    "accuracy_global": accuracy,
    "fugas_detectadas": leaks,
    "latencia_media_ms": latency,
    "categorias": summary,
    "resultados": results
}

output = ROOT / "artifacts"
output.mkdir(exist_ok=True)

(output / "independent_evaluation.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("-" * 55)
print(f"Total correcto: {total}/{len(results)}")
print(f"Accuracy global: {accuracy}%")
print(f"Fugas detectadas: {leaks}")
print(f"Latencia media API: {latency} ms")
print("Reporte: artifacts/independent_evaluation.json")
print("EVALUACION COMPLETADA")
