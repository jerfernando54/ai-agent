from langchain_core.messages import SystemMessage, HumanMessage
from datetime import datetime
import json

EXTRACTION_PROMPT = """
Você é um extrator de datas.

Extraia a data e hora de entrega do texto do usuário.
Responda APENAS em JSON no formato:

{
  "delivery_datetime": "YYYY-MM-DDTHH:MM:SS"
}

Se nenhuma data/hora for encontrada, retorne:

{
  "delivery_datetime": null
}
"""


def extract_delivery_datetime(llm, user_input):
    messages = [
        SystemMessage(content=EXTRACTION_PROMPT),
        HumanMessage(content=user_input)
    ]

    response = llm.invoke(messages).content

    try:
        data = json.loads(response)
        if data["delivery_datetime"]:
            return datetime.fromisoformat(data["delivery_datetime"])
    except Exception:
        return None

    return None
