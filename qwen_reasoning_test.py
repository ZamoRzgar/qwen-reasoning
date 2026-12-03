
import json
from urllib.request import Request, urlopen


def ask(prompt):
    payload = {
        "model": "qwen2:7b",
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0},
    }
    request = Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=180) as response:
        return json.load(response)["response"].strip()


questions = [
    ("Direct", "Which city is Tovan based in?"),
    ("Named", "Which city is Mira's employer, Tovan, based in?"),
    ("Two-hop", "Which city is Mira's employer based in?"),
    ("Name-first", "Which city is Tovan, Mira's employer, based in?"),
]

for city, other_city in [("Daro", "Veni"), ("Veni", "Daro")]:
    for relation in ["based", "hiring"]:
        facts = (
            f"Mira works at Tovan. Eli works at Sela. "
            f"Tovan is {relation} in {city}. Sela is based in {other_city}."
        )
        expected = city if relation == "based" else "unknown"

        for label, question in questions:
            prompt = (
                f"{facts} Using only these facts, {question} "
                "Give the city name, or say unknown if the facts are insufficient."
            )
            answer = ask(prompt)
            print(f"{label:7} | {relation:6} in {city} | expected: {expected:7} | Qwen: {answer}")
