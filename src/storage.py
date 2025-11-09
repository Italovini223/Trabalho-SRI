"""
Módulo de armazenamento: salva/recupera estruturas em JSON.
"""
import json
from typing import Dict


def save_json(obj: Dict, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def load_json(path: str) -> Dict:
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)
