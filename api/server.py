from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict

from .llm_client import invoke_llm


class Message(BaseModel):
    role: str
    content: str


class LLMRequest(BaseModel):
    messages: List[Message]


class LLMResponse(BaseModel):
    content: str


app = FastAPI(title="TMS LLM API")


@app.post("/llm/chat", response_model=LLMResponse)
def chat(request: LLMRequest):
    """Chat endpoint that accepts a list of messages and returns assistant content."""
    # convert pydantic models to simple dicts
    msgs = [m.model_dump() for m in request.messages]
    content = invoke_llm(msgs)
    return LLMResponse(content=content)

@app.get("/salute/{name}")
def salute(name: str) -> str:
    """A simple test function to verify the API is working."""
    return f"Hello, {name}!"