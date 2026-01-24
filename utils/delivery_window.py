from datetime import datetime


def build_delivery_window(
    date_start,
    date_end,
    time_start,
    time_end
):
    return {
        "start": datetime.combine(date_start, time_start).isoformat(),
        "end": datetime.combine(date_end, time_end).isoformat()
    }


def build_delivery_context(window: dict) -> str:
    return f"""
Janela de entrega obrigatória:
- Início: {window["start"]}
- Fim: {window["end"]}

Qualquer programação fora deste intervalo deve ser considerada inválida.
"""