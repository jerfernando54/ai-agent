import streamlit as st

from loaders.janelas_loader import load_janelas_entrega
from state.session import init_session, reset_session


def render_sidebar():
    init_session()

    with st.sidebar:
        st.title("Datapar AI Copilot")

        st.text("Current session:")
        st.code(st.session_state["session_id"])

        if st.button("Reset Session"):
            reset_session()
            st.rerun()
