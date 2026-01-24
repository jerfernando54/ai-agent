def load_regras(path="data/regras_operacionais.md"):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()
