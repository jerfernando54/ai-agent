
import streamlit as st
from state.session import init_session
from prompts.tms_system_prompt import GERAR_PROGRAMACAO_PROMPT, TMS_SYSTEM_PROMPT
import requests
from loaders.cargas_loader import load_cargas
from loaders.veiculos_loader import load_veiculos
from loaders.regras_loader import load_regras

from utils.date_extractor import extract_delivery_datetime
from validators.programacao_validator import validar_programacao
from prompts.tms_validation_prompt import TMS_VALIDATION_PROMPT
from datetime import datetime, time
from loaders.janelas_loader import load_janelas_entrega
from utils.delivery_window import build_delivery_window, build_delivery_context
from validators.input_validator import validar_janela_entrega

from ui.chat import render_chat as chat
# from rag.qdrant_client import init_collections
# from rag.embeddings import get_vector_size
# from rag.retriever import retrieve_memory
# from rag.memory_schema import MemoryType




API_URL = "http://localhost:8000/llm/chat"


def call_llm_api(messages):
    """Call the local LLM API. messages is a list of dicts with role/content."""
    print("Calling LLM API with messages:", messages)
    try:
        resp = requests.post(API_URL, json={"messages": messages}, timeout=60)
        resp.raise_for_status()
        return resp.json().get("content", "")
    except Exception as e:
        return f"[LLM API Error] {e}"

#====== SESSION MANAGEMENT ======#
init_session()

# init_collections(
#     vector_size=get_vector_size()
# )

chat()


# Carregar dados TMS na sessão, se ainda não carregados
if "dados_tms" not in st.session_state:
    st.session_state["dados_tms"] = {
        "cargas": load_cargas(),
        "veiculos": load_veiculos(),
        "regras": load_regras()
    }


if st.session_state["mode"] == "home":
    col1 = st.columns(1)[0]
    with col1:
        st.button("📦 Programar Cargas", use_container_width=True, on_click=lambda: st.session_state.update({"mode": "programming_options"}))

if st.session_state["mode"] == "programar":
    st.session_state.update({"mode": "programming_options"})
    st.rerun()

#====== MAIN PAGE ======#
if st.session_state["mode"] == "programming_options":
    st.button("⬅️", key="back_to_menu", on_click=lambda: st.session_state.update({"mode": "home"}))
    col1, col2 = st.columns(2)

    with col1:
        st.button(" Ponto a Ponto", use_container_width=True, on_click=lambda: st.session_state.update({"mode": "programar_ponto_a_ponto"}))

if st.session_state["mode"] == "programar_ponto_a_ponto":
    st.button("⬅️", key="back_to_menu",  on_click=lambda: st.session_state.update({"mode": "programming_options"}))
    st.button(
        "Gerar Programação", 
        key="new_programming", 
        use_container_width=True,
        disabled=st.session_state["agent_busy"],
        on_click=lambda: st.session_state.update({
            "pending_user_input": GERAR_PROGRAMACAO_PROMPT
        })
    )

    st.button("Opção... n", key="new_regras", use_container_width=True, on_click=lambda: st.session_state.update({"mode": "programar_ponto_a_ponto"}))

for msg in st.session_state["messages"]:
    avatar = "👤" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

user_input = st.chat_input(
    "Pergunte sobre a programação de carga...",
    disabled=st.session_state["agent_busy"]
)

def build_llm_messages(system_prompt, chat_history):
    messages = [{"role": "system", "content": system_prompt}]

    for msg in chat_history:
        if msg["role"] == "user":
            messages.append({"role": "user", "content": msg["content"]})
        elif msg["role"] == "assistant":
            messages.append({"role": "assistant", "content": msg["content"]})

    return messages

def is_explanation_request(user_input):
    keywords = [
        "por que",
        "porque",
        "explique",
        "justifique",
        "motivo"
    ]
    return any(k in user_input.lower() for k in keywords)

if "pending_user_input" in st.session_state:
    user_input = st.session_state.pop("pending_user_input")

if user_input:
    st.session_state["agent_busy"] = True

    try:
        if "last_programacao" not in st.session_state:
            st.session_state["last_programacao"] = None

        # salvar pergunta do usuário
        st.session_state["messages"].append({
            "role": "user",
            "content": user_input
        })
        
        contexto_tms = f"""
            REGRAS OPERACIONAIS:
            {st.session_state["dados_tms"]["regras"]}

            VEÍCULOS DISPONÍVEIS:
            {st.session_state["dados_tms"]["veiculos"].to_string(index=False)}

            CARGAS REGISTRADAS:
            {st.session_state["dados_tms"]["cargas"].to_string(index=False)}
        """

        # ===== MODO EXPLICAÇÃO =====
        if is_explanation_request(user_input) and st.session_state["last_programacao"]:

            explanation_prompt = f"""
                Programação de carga sugerida:
                {st.session_state["last_programacao"]}

                Pergunta do planejador:
                {user_input}
            """
            messages = [
                {"role": "system", "content": TMS_SYSTEM_PROMPT},
                {"role": "system", "content": contexto_tms},
                {"role": "user", "content": explanation_prompt}
            ]

            with st.status("🤖 Gerando resposta...", expanded=True):
                assistant_response = call_llm_api(messages)

        # ===== MODO SUGESTÃO =====
        else:
            messages = [
                {"role": "system", "content": TMS_SYSTEM_PROMPT},
                {"role": "system", "content": contexto_tms},
                {"role": "user", "content": user_input}
            ]

            with st.status("🤖 Gerando resposta...", expanded=True):
                assistant_response = call_llm_api(messages)

            # atualizar última programação
            st.session_state["last_programacao"] = assistant_response

            # limpar violações antigas
            st.session_state["violacoes"] = validar_programacao(
                assistant_response,
                st.session_state["dados_tms"]
            )

        # salvar resposta do assistente
        st.session_state["messages"].append({
            "role": "assistant",
            "content": assistant_response
        })

        # ===== EXPLICAÇÃO DAS VIOLAÇÕES =====
        if st.session_state.get("violacoes"):
            violations_text = "\n".join(
                f"- [{v['severidade']}] {v['descricao']}"
                for v in st.session_state["violacoes"]
            )

            explicacao = call_llm_api([
                {"role": "system", "content": TMS_VALIDATION_PROMPT},
                {"role": "user", "content": f"""
                Programação de carga:
                {st.session_state["last_programacao"]}

                Violações encontradas:
                {violations_text}
                """}
            ])

            st.session_state["messages"].append({
                "role": "assistant",
                "content": explicacao
            })
    finally:
        st.session_state["agent_busy"] = False

    st.rerun()
