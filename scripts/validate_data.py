import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def validate_data():
    entries = json.loads(
        (ROOT / "data/faq_comercios.json").read_text(encoding="utf-8")
    )
    if not isinstance(entries, list) or not entries:
        raise ValueError("Base de conocimiento vacia o invalida")

    ids = set()
    questions = set()
    topics = set()

    for entry in entries:
        for field in ("id", "tema", "titulo", "respuesta", "fuente"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                raise ValueError(f"Campo invalido: {field}")

        if entry["id"] in ids:
            raise ValueError("ID duplicado")

        ids.add(entry["id"])
        topics.add(entry["tema"])

        if not isinstance(entry.get("preguntas"), list) or not entry["preguntas"]:
            raise ValueError("Preguntas invalidas")

        for question in entry["preguntas"]:
            if not isinstance(question, str) or not question.strip():
                raise ValueError("Pregunta invalida")

            normalized = " ".join(question.casefold().split())
            if normalized in questions:
                raise ValueError("Pregunta duplicada")

            questions.add(normalized)

    print("VALIDACION DE DATOS: OK")
    print(f"Registros FAQ: {len(entries)}")
    print(f"Temas: {len(topics)}")
    print(f"Preguntas unicas: {len(questions)}")
    print("Duplicados: 0")
    print("Campos obligatorios: OK")

if __name__ == "__main__":
    validate_data()
