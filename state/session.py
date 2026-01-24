import uuid
import streamlit as st

def init_session ():
    if 'session_id' not in st.session_state:
        st.session_state['session_id'] = str(uuid.uuid4())

    if "messages" not in st.session_state:
        st.session_state["messages"] = []

def reset_session ():
    st.session_state['session_id'] = str(uuid.uuid4())
    st.session_state["messages"] = []