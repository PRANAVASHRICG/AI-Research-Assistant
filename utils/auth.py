import streamlit as st
from utils.supabase_client import get_supabase_client


def login(email, password):

    supabase = get_supabase_client()

    response = supabase.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    return response


def logout():

    supabase = get_supabase_client()

    supabase.auth.sign_out()

    st.session_state["logged_in"] = False
    st.session_state["user"] = None
    st.session_state["role"] = None