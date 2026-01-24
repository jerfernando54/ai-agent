import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def load_janelas_entrega():
    path = DATA_DIR / "janelas_entrega.json"

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
