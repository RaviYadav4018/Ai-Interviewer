from pathlib import Path

import streamlit as st

from auth import create_account, login_account
from landing_page import start_demo


# Render a controlled HTML fragment for the authentication pages.
def render_auth_html(content):
    st.markdown(content, unsafe_allow_html=True)


# Clear password values held by Streamlit widgets after an auth action.
def clear_password_fields():
    st.session_state["login_password"] = ""
    st.session_state["signup_password"] = ""
    st.session_state["signup_confirm"] = ""


# Change account forms without retaining passwords from the previous form.
def switch_auth_view(view):
    clear_password_fields()
    st.session_state["auth_view"] = view


# Return to the landing page and discard unfinished password entries.
def return_to_home():
    clear_password_fields()
    st.session_state["app_page"] = "landing"


# Show a compact account header with home and demo navigation.
def render_auth_header():
    home, brand, demo = st.columns([1, 1.4, 1])
    with home:
        st.button("← Home", key="auth_home", on_click=return_to_home)
    with brand:
        render_auth_html(
            '<div class="auth-brand"><span class="lp-logo">'
            '<svg aria-hidden="true" width="23" height="23" viewBox="0 0 24 24" fill="none" '
            'stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-5 4v-4.2A2.5 2.5 0 0 1 4 13.5z"/>'
            '<path d="M9 9v2M12 7v6M15 9v2"/></svg></span>AI Interviewer</div>'
        )
    with demo:
        st.button(
            "Try Demo →",
            key="auth_try_demo",
            use_container_width=True,
            on_click=start_demo,
        )


# Save a successful login and open the existing interview application.
def finish_sign_in(email):
    st.session_state["is_authenticated"] = True
    st.session_state["user_email"] = email
    st.session_state["demo_mode"] = False
    st.session_state["app_page"] = "interview"


# Authenticate the submitted login and clear the password from session memory.
def submit_login():
    email = st.session_state.get("login_email", "")
    password = st.session_state.get("login_password", "")
    try:
        user = login_account(email, password)
        finish_sign_in(user["email"])
    except Exception as error:
        st.session_state["auth_error"] = str(error)
    st.session_state["login_password"] = ""


# Create the submitted account and clear both password fields from session memory.
def submit_signup():
    email = st.session_state.get("signup_email", "")
    password = st.session_state.get("signup_password", "")
    confirm = st.session_state.get("signup_confirm", "")
    try:
        if password != confirm:
            raise Exception("Those passwords do not match.")
        account = create_account(email, password)
        if account["authenticated"]:
            finish_sign_in(account["email"])
        else:
            st.session_state["auth_notice"] = account["message"]
            st.session_state["auth_view"] = "login"
    except Exception as error:
        st.session_state["auth_error"] = str(error)
    st.session_state["signup_password"] = ""
    st.session_state["signup_confirm"] = ""


# Show the login form and validate credentials with the configured provider.
def render_login_form():
    render_auth_html(
        '<div class="auth-heading"><p class="lp-eyebrow">Welcome back</p>'
        '<h1>Sign in to continue</h1><p>Use your account to continue your interview practice.</p></div>'
    )
    if error := st.session_state.pop("auth_error", None):
        st.error(error)
    if notice := st.session_state.pop("auth_notice", None):
        st.success(notice)
    with st.form("login_form"):
        st.text_input("Email address", key="login_email", placeholder="you@example.com")
        st.text_input("Password", key="login_password", type="password")
        st.form_submit_button(
            "Log in",
            use_container_width=True,
            on_click=submit_login,
        )
    switch = st.columns([1, 1])[0]
    with switch:
        st.button(
            "Create an account",
            key="auth_show_signup",
            on_click=switch_auth_view,
            args=("signup",),
        )


# Show the account form and handle immediate or email-confirmed signups.
def render_signup_form():
    render_auth_html(
        '<div class="auth-heading"><p class="lp-eyebrow">Create your account</p>'
        '<h1>Start practicing with confidence.</h1>'
        '<p>Create an account to access your interview workspace.</p></div>'
    )
    with st.form("signup_form"):
        st.text_input("Email address", key="signup_email", placeholder="you@example.com")
        st.text_input("Password", key="signup_password", type="password")
        st.text_input("Confirm password", key="signup_confirm", type="password")
        st.form_submit_button(
            "Create account",
            use_container_width=True,
            on_click=submit_signup,
        )
    if error := st.session_state.pop("auth_error", None):
        st.error(error)
    if notice := st.session_state.pop("auth_notice", None):
        st.success(notice)
    st.button(
        "Already have an account? Sign in",
        key="auth_show_login",
        on_click=switch_auth_view,
        args=("login",),
    )


# Load the shared blue-and-white styles and display the selected account screen.
def render_auth_page():
    css_path = Path(__file__).parent / "assets" / "css" / "landing.css"
    css = css_path.read_text(encoding="utf-8")
    render_auth_html(f"<style>{css}</style><div class='lp-scope-marker' aria-hidden='true'></div>")
    render_auth_header()
    render_auth_html('<div class="auth-rule"></div>')
    center = st.columns([1, 1.15, 1])[1]
    with center:
        if st.session_state.get("auth_view", "login") == "signup":
            render_signup_form()
        else:
            render_login_form()
        render_auth_html(
            '<div class="auth-footnote">Prefer to look around first? '
            'Use <b>Try Demo</b> above to open the existing interview flow without an account.</div>'
        )
