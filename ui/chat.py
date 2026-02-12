import streamlit as st
from ui.sidebar import render_sidebar as sidebar

def render_chat():

    # sidebar()

    #====== PAGE CONFIG ======#
    st.set_page_config(
        page_title="Assistente de Programação de Cargas",
        page_icon="🚛",
        layout="wide"
    )

    st.markdown("""
        <p style='color:gray'>
        Olá! Sou seu assistente virtual para ajudar na programação de cargas e otimização de rotas.
        </p>
    """, unsafe_allow_html=True)

    if "agent_busy" not in st.session_state:
        st.session_state["agent_busy"] = False


    if "mode" not in st.session_state:
        st.session_state["mode"] = "home"