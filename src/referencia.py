import json
import os


def salvar_referencia(dados, arquivo):
    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    if os.path.exists(arquivo):
        os.chmod(arquivo, 0o644)

    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)


def carregar_referencia(arquivo):
    with open(arquivo, "r", encoding="utf-8") as f:
        return json.load(f)
