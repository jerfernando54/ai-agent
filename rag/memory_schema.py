from enum import Enum

class MemoryType(str, Enum):
    PROGRAMACAO = "programacoes"
    VALIDACAO = "validacoes"



# from enum import Enum

# class MemoryType(str, Enum):
#     PROGRAMACAO = "programacao"
#     VIOLACAO = "violacao"
#     REGRA = "regra"
#     DECISAO = "decisao"

# COLLECTIONS = [
#     MemoryType.PROGRAMACAO.value,
#     MemoryType.VIOLACAO.value,
#     MemoryType.REGRA.value,
#     MemoryType.DECISAO.value,
# ]