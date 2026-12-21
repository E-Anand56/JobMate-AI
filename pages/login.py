import os

import streamlit as st
from dotenv import load_dotenv

from database import AccountAlreadyExistsError, Database
from site_ui import logout_user, render_navigation


load_dotenv()
database = Database(os.getenv("DATABASE_URL", "job_assistant.db"))
st.set_page_config(
    page_title="Login / Sign Up",
    layout="wide",
    initial_sidebar_state="collapsed",
)
render_navigation()

st.markdown(
    """
    <style>
    .stApp {
        background:radial-gradient(ellipse at 82% 86%,#34206e 0,transparent 48%),
                   linear-gradient(120deg,#0b1026 0%,#11143b 58%,#0d102c 100%);
        color:#f8fafc;
        font-family:Inter,"Segoe UI",sans-serif;
    }
    .auth-intro {max-width:620px; margin:0 auto 20px; text-align:center; color:#f8fafc;}
    .auth-intro h1 {color:#f8fafc; font-size:36px; margin-bottom:8px;}
    .auth-intro p {color:#dedcf0;}
    .stApp [data-testid="stVerticalBlockBorderWrapper"] {
        background:#fff !important;
        border:1px solid #e8e2fa !important;
        border-radius:16px;
        box-shadow:0 7px 20px rgba(84,48,145,.12);
        color:#11152d;
    }
    .stApp [data-testid="stVerticalBlockBorderWrapper"] h1,
    .stApp [data-testid="stVerticalBlockBorderWrapper"] h2,
    .stApp [data-testid="stVerticalBlockBorderWrapper"] h3,
    .stApp [data-testid="stVerticalBlockBorderWrapper"] label,
    .stApp [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stWidgetLabel"] p,
    .stApp [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] {
        color:#11152d !important;
    }
    .stApp [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] {
        color:#55566b !important;
    }
    .stApp input {
        color:#11152d !important;
        background:#fff !important;
        border-color:#cfc8e5 !important;
    }
    .stApp input:focus {border-color:#9333ea !important; box-shadow:0 0 0 1px #9333ea !important;}
    .stApp button[kind="primary"] {
        background:linear-gradient(100deg,#9333ea,#7c3aed) !important;
        border-color:transparent !important;
        color:#fff !important;
    }
    .st-key-auth-links button {
        padding:0; border:0 !important; background:transparent !important;
        color:#7c3aed !important; text-decoration:underline; box-shadow:none !important;
    }
    .st-key-forgot-password-view button {
        color:#5b21b6 !important; background:#fff !important;
        border:1px solid #cfc8e5 !important;
    }
    .stApp [data-testid="stAlertContainer"] [data-testid="stAlertContentError"] {
        padding:10px 12px; border-radius:8px; background:#fee2e2 !important;
    }
    .stApp [data-testid="stAlertContainer"] [data-testid="stAlertContentInfo"] {
        padding:10px 12px; border-radius:8px; background:#f3e8ff !important;
    }
    .stApp [data-testid="stAlertContentError"] p {
        color:#991b1b !important; font-weight:600; opacity:1 !important;
    }
    .stApp [data-testid="stAlertContentInfo"] p {
        color:#5b21b6 !important; font-weight:600; opacity:1 !important;
    }
    @media (max-width:650px) {
        .auth-intro h1 {font-size:30px;}
    }
    </style>
    <div class="auth-intro">
      <h1>Welcome</h1>
      <p>Sign in or create an account to manage your job search.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "auth_view" not in st.session_state:
    st.session_state.auth_view = "login"

if "auth_notice" in st.session_state:
    st.info(st.session_state.pop("auth_notice"))

authenticated_user = st.session_state.get("authenticated_user")
if isinstance(authenticated_user, dict):
    st.info(f"You are signed in as {authenticated_user['email']}.")
    st.page_link("pages/assistant.py", label="Open the assistant")
    if st.button("Log out", key="login_logout"):
        logout_user()
        st.rerun()
    st.stop()

if st.session_state.auth_view == "create":
    with st.container(border=True, key="auth-card"):
        st.subheader("Create Account")
        with st.form("create_account_form"):
            name = st.text_input("Name", key="create_name", autocomplete="off")
            email = st.text_input("Email address", key="create_email", autocomplete="off")
            password = st.text_input(
                "Password",
                type="password",
                key="create_password",
                autocomplete="new-password",
            )
            st.caption("Use at least 8 characters.")
            create_submitted = st.form_submit_button("Create Account", type="primary", use_container_width=True)
        if create_submitted:
            try:
                database.create_user(name, email, password)
            except AccountAlreadyExistsError:
                st.error("An account with this email already exists. Please log in.")
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.session_state["login_email"] = email.strip()
                st.session_state["auth_view"] = "login"
                st.session_state["auth_notice"] = "Account created. You can now log in."
                st.rerun()
else:
    if st.session_state.auth_view == "forgot":
        with st.container(border=True, key="forgot-password-view"):
            st.subheader("Forgot Password")
            st.info(
                "For your account's safety, password recovery is only available from "
                "the computer where this app is installed."
            )
            st.markdown(
                """
                1. Open a terminal in the project folder.
                2. Run `python reset_password.py`.
                3. Enter your account email and choose a new password when prompted.

                Password input is hidden while you type. This local reset does not send email.
                """
            )
            if st.button("Back to Login"):
                st.session_state.auth_view = "login"
                st.rerun()
    else:
        with st.container(border=True, key="auth-card"):
            st.subheader("Login")
            with st.form("login_form"):
                email = st.text_input(
                    "Email address",
                    key="login_email",
                    autocomplete="username",
                )
                password = st.text_input(
                    "Password",
                    type="password",
                    autocomplete="current-password",
                )
                login_submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
            if login_submitted:
                user = database.authenticate_user(email, password)
                if user is None:
                    st.error("Email or password is incorrect.")
                else:
                    st.session_state["authenticated_user"] = user
                    st.switch_page("pages/assistant.py")

            with st.container(key="auth-links"):
                create_col, forgot_col = st.columns(2)
                with create_col:
                    if st.button("Create Account", key="auth_create_link"):
                        st.session_state.auth_view = "create"
                        st.rerun()
                with forgot_col:
                    if st.button("Forgot Password?", key="auth_forgot_link"):
                        st.session_state.auth_view = "forgot"
                        st.rerun()
