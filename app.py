"""
app.py
------
ArenaMind - AI-Powered Smart Stadium Assistant for FIFA World Cup 2026.

Main Streamlit entry point: handles login/registration, applies
accessibility-aware theming, and routes each authenticated user to the
dashboard matching their role (admin / organizer / volunteer / fan).

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from auth import AuthError, ROLES, login_user, register_user
from config import settings
from database import init_db
from utils.logger import get_logger

logger = get_logger("app")

st.set_page_config(
    page_title="ArenaMind | Smart Stadium Assistant",
    page_icon="🏟️",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# ---------------------------------------------------------------------------
# Theming - stadium command-center palette (navy / pitch-green / gold),
# with high-contrast & large-font accessibility overrides.
# ---------------------------------------------------------------------------

def inject_css():
    high_contrast = st.session_state.get("high_contrast", False)
    large_font = st.session_state.get("large_font", False)

    base_bg = "#05070D" if high_contrast else "#0B1220"
    accent_gold = "#F2C14E"
    accent_green = "#1E7A46"
    text_color = "#FFFFFF" if high_contrast else "#E7ECF5"
    font_size = "19px" if large_font else "16px"

    st.markdown(f"""
    <style>
        html, body, [class*="css"] {{
            font-size: {font_size};
        }}
        .stApp {{
            background: linear-gradient(180deg, {base_bg} 0%, #0F1B33 100%);
            color: {text_color};
        }}
        section[data-testid="stSidebar"] {{
            background: #060A14;
            border-right: 2px solid {accent_gold};
        }}
        h1, h2, h3 {{
            color: {accent_gold} !important;
            letter-spacing: 0.3px;
        }}
        .stButton>button {{
            background: {accent_green};
            color: white;
            border-radius: 8px;
            border: 1px solid {accent_gold};
            font-weight: 600;
        }}
        .stButton>button:hover {{
            background: {accent_gold};
            color: #0B1220;
        }}
        div[data-testid="stMetric"] {{
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(242,193,78,0.35);
            border-radius: 10px;
            padding: 10px;
        }}
        .stTabs [data-baseweb="tab"] {{
            font-weight: 600;
        }}
    </style>
    """, unsafe_allow_html=True)


inject_css()

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------

if "user" not in st.session_state:
    st.session_state.user = None


def render_login():
    st.markdown(f"<h1 style='text-align:center;'>🏟️ {settings.APP_NAME}</h1>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center;'>{settings.APP_TAGLINE}</p>", unsafe_allow_html=True)

    left, mid, right = st.columns([1, 1.4, 1])
    with mid:
        login_tab, register_tab = st.tabs(["🔐 Login", "📝 Register"])

        with login_tab:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
                if submitted:
                    try:
                        user = login_user(username, password)
                        st.session_state.user = user
                        st.success(f"Welcome, {user['full_name'] or user['username']}!")
                        st.rerun()
                    except AuthError as exc:
                        st.error(str(exc))

            with st.expander("Demo accounts"):
                st.code(
                    "admin / Admin@123\n"
                    "organizer1 / Organizer@123\n"
                    "volunteer1 / Volunteer@123\n"
                    "fan1 / Fan@123",
                    language="text",
                )

        with register_tab:
            with st.form("register_form"):
                r_username = st.text_input("Choose a username")
                r_full_name = st.text_input("Full name")
                r_password = st.text_input("Choose a password", type="password")
                r_role = st.selectbox("Role", [r for r in ROLES if r != "admin"])
                r_language = st.selectbox("Preferred language", list(settings.SUPPORTED_LANGUAGES.keys()))
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
                if submitted:
                    try:
                        user = register_user(r_username, r_password, r_role, r_full_name, r_language)
                        st.session_state.user = user
                        st.success("Account created! You are now logged in.")
                        st.rerun()
                    except AuthError as exc:
                        st.error(str(exc))


def render_sidebar(user: dict):
    with st.sidebar:
        st.markdown(f"### 🏟️ {settings.APP_NAME}")
        st.caption(settings.APP_TAGLINE)
        st.divider()
        st.write(f"👤 **{user['full_name'] or user['username']}**")
        st.write(f"Role: `{user['role']}`")
        st.write(f"Language: `{user.get('language', 'English')}`")
        st.divider()
        if st.button("🚪 Log out", use_container_width=True):
            st.session_state.user = None
            st.rerun()
        st.divider()
        st.caption(f"ArenaMind v{settings.VERSION}")
        from ai.gemini_client import is_online
        status = "🟢 Gemini connected" if is_online() else "🟡 Offline AI mode (rule-based fallback)"
        st.caption(status)


def render_dashboard(user: dict):
    render_sidebar(user)
    role = user["role"]

    if role == "fan":
        from dashboards import fan_dashboard
        fan_dashboard.render(user)

    elif role == "volunteer":
        from dashboards import volunteer_dashboard
        volunteer_dashboard.render(user)

    elif role in ("organizer", "admin"):
        from dashboards import organizer_dashboard
        organizer_dashboard.render(user)

    else:
        st.error("Unknown role. Please contact an administrator.")


def main():
    if st.session_state.user is None:
        render_login()
    else:
        render_dashboard(st.session_state.user)


main()
