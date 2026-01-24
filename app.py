
import streamlit as st
from state.session import init_session, reset_session
from prompts.tms_system_prompt import TMS_SYSTEM_PROMPT
from langchain_ollama import ChatOllama
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)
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

st.markdown("""
<style>
button {
    height: 3.5em;
    font-size: 1.05em;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

#====== PAGE CONFIG ======#
st.set_page_config(
    page_title="Assistente de Programação de Cargas",
    page_icon="🚛",
    layout="wide"
)

st.markdown("""
<h2 style='margin-bottom:0'>🚛 Assistente de Programação de Carga</h2>
<p style='color:gray'>
Escolha uma opção para começar ou faça sua pergunta livremente.
</p>
""", unsafe_allow_html=True)


#====== LLM SETUP ======#
llm = ChatOllama(
    model="llama3.1:8b",
    temperature=0.2
)

#====== SESSION MANAGEMENT ======#
init_session()

if "mode" not in st.session_state:
    st.session_state["mode"] = "home"

# st.subheader("📦 Janela de Entrega")

# janelas = load_janelas_entrega()

# tipo_janela = st.selectbox(
#     "Tipo de janela",
#     list(janelas.keys())
# )

# col1, col2 = st.columns(2)

# with col1:
#     delivery_start_date = st.date_input(
#         "Data iníciogjh",
#         datetime.today()
#     )
#     delivery_start_time = st.time_input(
#         "Hora início",
#         time.fromisoformat(janelas[tipo_janela]["start"])
#     )

# with col2:
#     delivery_end_date = st.date_input(
#         "Data fim",
#         datetime.today()
#     )
#     delivery_end_time = st.time_input(
#         "Hora fim",
#         time.fromisoformat(janelas[tipo_janela]["end"])
#     )

# delivery_window = build_delivery_window(
#     delivery_start_date,
#     delivery_end_date,
#     delivery_start_time,
#     delivery_end_time
# )

# delivery_context = build_delivery_context(delivery_window)


janelas = load_janelas_entrega()
tipo_janela = st.sidebar.selectbox(
    "Tipo de janela",
    list(janelas.keys())
)
hora_inicio = janelas[tipo_janela]["start"]
hora_fim = janelas[tipo_janela]["end"]

# Carregar dados TMS na sessão, se ainda não carregados
if "dados_tms" not in st.session_state:
    st.session_state["dados_tms"] = {
        "cargas": load_cargas(),
        "veiculos": load_veiculos(),
        "regras": load_regras()
    }


#====== SIDEBAR ======#
with st.sidebar:
    st.title("Datapar AI Copilot")
    st.markdown("Copiloto de Programação de Carga.")

    st.text("Current session:")
    st.code(st.session_state['session_id'])
    st.markdown("---")


    if st.button("Reset Session"):
        reset_session()
        st.rerun()

if st.session_state["mode"] == "home":

    st.markdown("""
    <div style="padding: 1.5rem; border-radius: 12px; background-color: #0f172a; color: white;">
        <h2>👋 Olá!</h2>
        <p>Sou o <strong>Assistente de Programação de Carga</strong>.</p>
        <p>Escolha uma opção para começar ou digite sua pergunta.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📦 Programar Cargas", use_container_width=True):
            st.session_state["mode"] = "programar"
            # st.rerun()

    with col2:
        if st.button("⚠️ Verificar Restrições", use_container_width=True):
            st.session_state["mode"] = "restricoes"
            # st.rerun()

    with col3:
        if st.button("🚚 Motoristas Disponíveis", use_container_width=True):
            st.session_state["mode"] = "motoristas"
            # st.rerun()

#====== MAIN PAGE ======#
if st.session_state["mode"] == "programar":
    st.session_state["messages"].append({
        "role": "assistant",
        "content": (
            "📦 Vamos programar cargas.\n\n"
            "Você pode dizer algo como:\n"
            "- *Agende a carga C001 para amanhã às 7h*\n"
            "- *Sugira uma programação para todas as cargas pendentes*"
        )
    })
    st.session_state["mode"] = "chat"
    st.rerun()

if st.session_state["mode"] == "restricoes":
    st.session_state["messages"].append({
        "role": "assistant",
        "content": (
            "⚠️ Posso verificar restrições operacionais.\n\n"
            "Exemplos:\n"
            "- *Essa programação viola alguma regra?*\n"
            "- *Quais cargas estão fora da janela de entrega?*"
        )
    })
    st.session_state["mode"] = "chat"
    st.rerun()

if st.session_state["mode"] == "motoristas":
    st.session_state["messages"].append({
        "role": "assistant",
        "content": (
            "🚚 Vamos analisar disponibilidade de motoristas.\n\n"
            "Você pode perguntar:\n"
            "- *Quais motoristas estão disponíveis amanhã?*\n"
            "- *Existe motorista habilitado para carga perigosa?*"
        )
    })
    st.session_state["mode"] = "chat"
    st.rerun()


for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Pergunte sobre a programação de carga...")

def build_llm_messages(system_prompt, chat_history):
    messages = [SystemMessage(content=system_prompt)]

    for msg in chat_history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))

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

if user_input:

    if "last_programacao" not in st.session_state:
        st.session_state["last_programacao"] = None

    # salvar pergunta do usuário
    st.session_state["messages"].append({
        "role": "user",
        "content": user_input
    })
    
    # delivery_datetime = extract_delivery_datetime(llm, user_input)

    # erros_janela = validar_janela_entrega(
    #     delivery_window,
    #     delivery_datetime
    # )

    # if erros_janela:
    #     st.session_state["messages"].append({
    #         "role": "assistant",
    #         "content": "🚫 Solicitação inválida:\n" + "\n".join(f"- {e}" for e in erros_janela)
    #     })
    #     st.rerun()

    contexto_tms = f"""
        REGRAS OPERACIONAIS:
        {st.session_state["dados_tms"]["regras"]}

        VEÍCULOS DISPONÍVEIS:
        {st.session_state["dados_tms"]["veiculos"].to_string(index=False)}

        CARGAS REGISTRADAS:
        {st.session_state["dados_tms"]["cargas"].to_string(index=False)}
    """

    # FINAL_SYSTEM_PROMPT = f"""
    #     {TMS_SYSTEM_PROMPT}

    #     {delivery_context}
    # """


    # ===== MODO EXPLICAÇÃO =====
    if is_explanation_request(user_input) and st.session_state["last_programacao"]:

        explanation_prompt = f"""
            Programação de carga sugerida:
            {st.session_state["last_programacao"]}

            Pergunta do planejador:
            {user_input}
        """

        messages = [
            SystemMessage(content=TMS_SYSTEM_PROMPT),
            SystemMessage(content=contexto_tms),
            HumanMessage(content=explanation_prompt)
        ]
        
        assistant_response = llm.invoke(messages).content

    # ===== MODO SUGESTÃO =====
    else:
        messages = [
            SystemMessage(content=TMS_SYSTEM_PROMPT),
            SystemMessage(content=contexto_tms),
            HumanMessage(content=user_input)
        ]

        assistant_response = llm.invoke(messages).content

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

        messages = [
            SystemMessage(content=TMS_VALIDATION_PROMPT),
            HumanMessage(content=f"""
            Programação de carga:
            {st.session_state["last_programacao"]}

            Violações encontradas:
            {violations_text}
            """)
        ]

        explicacao = llm.invoke(messages).content

        st.session_state["messages"].append({
            "role": "assistant",
            "content": explicacao
        })

    st.rerun()
