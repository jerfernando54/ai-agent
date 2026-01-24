import re

def validar_programacao(programacao: str, dados_tms: dict):
    violacoes = []

    cargas_df = dados_tms["cargas"]
    veiculos_df = dados_tms["veiculos"]

    # Mapas rápidos
    peso_cargas = dict(zip(cargas_df["id"], cargas_df["peso_kg"]))
    capacidade_veiculos = dict(zip(veiculos_df["id"], veiculos_df["capacidade_kg"]))

    # Regex simples para blocos de veículo
    blocos = re.split(r"Veículo\s+", programacao)

    for bloco in blocos:
        if not bloco.strip():
            continue

        linhas = bloco.strip().splitlines()
        veiculo_id = linhas[0].replace(":", "").strip()

        if veiculo_id not in capacidade_veiculos:
            continue

        capacidade = capacidade_veiculos[veiculo_id]
        peso_total = 0

        for linha in linhas[1:]:
            match = re.search(r"Carga\s+(C\d+)", linha)
            if match:
                carga_id = match.group(1)
                peso_total += peso_cargas.get(carga_id, 0)

        if peso_total > capacidade:
            violacoes.append({
                "tipo": "CAPACIDADE_VEICULO",
                "descricao": (
                    f"O veículo {veiculo_id} possui capacidade de {capacidade} kg, "
                    f"mas foi alocado com {peso_total} kg."
                ),
                "severidade": "ALTA"
            })

    return violacoes
