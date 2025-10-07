import streamlit as st
import os


SESSION_FILE = ".session"


def load_session():
    if not os.path.exists(SESSION_FILE):
        st.session_state.token = None
        return
    with open(SESSION_FILE, "r") as f:
        st.session_state.token = f.read()


def save_session(token):
    with open(SESSION_FILE, "w") as f:
        f.write(token)


def clear_session():
    if os.path.exists(SESSION_FILE):
        os.remove(SESSION_FILE)
