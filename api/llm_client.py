import os
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage


MODEL = os.environ.get("LLM_MODEL", "llama3.1:8b")
TEMPERATURE = float(os.environ.get("LLM_TEMPERATURE", "0.2"))


llm = ChatOllama(
    model=MODEL,
    temperature=TEMPERATURE
)


def invoke_llm(messages):
    """Invoke the ChatOllama LLM using a list of message dicts.

    messages: list of dicts with keys: role ('system'|'user'|'assistant'), content
    Returns assistant text content (str).
    """
    msgs = []
    for m in messages:
        role = m.get("role")
        content = m.get("content", "")
        if role == "system":
            msgs.append(SystemMessage(content=content))
        elif role == "user":
            msgs.append(HumanMessage(content=content))
        elif role == "assistant":
            msgs.append(AIMessage(content=content))

    response = llm.invoke(msgs)
    return response.content
