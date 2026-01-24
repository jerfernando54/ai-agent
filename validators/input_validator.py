def validar_janela_entrega(janela, data_entrega):
    erros = []

    inicio = janela["start"]
    fim = janela["end"]
    entrega = data_entrega.isoformat() if data_entrega else "None"
    
    if data_entrega is None:
        # erros.append("Não foi possível identificar a data/hora da entrega.")
        return []

    if data_entrega < inicio:
        erros.append("A entrega está antes do início da janela permitida.")

    if data_entrega > fim:
        erros.append("A entrega está após o fim da janela permitida.")

    return erros
