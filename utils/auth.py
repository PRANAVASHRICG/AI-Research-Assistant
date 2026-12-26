
import streamlit as st
from utils.supabase_client import get_supabase_client


APP_URL = "https://ai-research-assistant-n8v6rfcwiz8othawf6sym6.streamlit.app/"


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


def register(name, email, password):

    supabase = get_supabase_client()

    response = supabase.auth.sign_up({
        "email": email,
        "password": password,
        "options": {
            "data": {
                "full_name": name
            },
            "email_redirect_to": APP_URL
        }
    })

    return response
