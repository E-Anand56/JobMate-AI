import json

import streamlit as st
import streamlit.components.v1 as components


_LANDING_SECTIONS = {"home", "features", "how-it-works", "pricing"}
_ALL_SECTIONS = _LANDING_SECTIONS | {"create-account", "forgot-password"}


def logout_user() -> None:
    session_keys = (
        "authenticated_user",
        "resume_text",
        "profile",
        "profile_approved",
        "job_matches",
    )
    for key in session_keys:
        st.session_state.pop(key, None)

    for key in list(st.session_state):
        if key.startswith(("resume_upload_", "job_upload_")):
            st.session_state.pop(key, None)
    st.session_state["auth_view"] = "login"


def scroll_to_anchor(target_id: str) -> None:
    if target_id not in _ALL_SECTIONS:
        raise ValueError(f"Unknown page section: {target_id}")

    section_id = json.dumps(target_id)
    components.html(
        f"""
        <script>
        const sectionId = {section_id};
        let attempts = 0;
        function scrollToSection() {{
            const section = window.parent.document.getElementById(sectionId);
            if (section) {{
                section.scrollIntoView({{behavior: "smooth", block: "start"}});
            }} else if (attempts++ < 30) {{
                window.setTimeout(scrollToSection, 100);
            }}
        }}
        window.setTimeout(scrollToSection, 100);
        </script>
        """,
        height=0,
    )


def render_navigation(is_home: bool = False) -> None:
    def open_section(section_id: str) -> None:
        st.session_state["site_scroll_target"] = section_id
        if not is_home:
            st.switch_page("app.py")

    with st.container(key="site-navigation"):
        brand_col, links_col, actions_col = st.columns([2.8, 4.8, 3.2], vertical_alignment="center")
        with brand_col:
            if st.button("▣  JobMate AI", key="nav_brand", use_container_width=True):
                open_section("home")

        with links_col:
            home, features, how_it_works, pricing = st.columns(4)
            with home:
                if st.button("Home", key="nav_home", use_container_width=True):
                    open_section("home")
            with features:
                if st.button("Features", key="nav_features", use_container_width=True):
                    open_section("features")
            with how_it_works:
                if st.button("How It Works", key="nav_how_it_works", use_container_width=True):
                    open_section("how-it-works")
            with pricing:
                if st.button("Pricing", key="nav_pricing", use_container_width=True):
                    open_section("pricing")

        with actions_col:
            demo_col, login_col = st.columns([1, 1.4])
            with demo_col:
                if st.button("Try Demo", key="nav_demo", type="primary", use_container_width=True):
                    st.switch_page("pages/demo.py")
            with login_col:
                if st.session_state.get("authenticated_user"):
                    if st.button("Log out", key="nav_logout", use_container_width=True):
                        logout_user()
                        st.switch_page("app.py")
                elif st.button("Login / Sign Up", key="nav_login", use_container_width=True):
                    st.session_state["auth_view"] = "login"
                    st.switch_page("pages/login.py")

    target_id = st.session_state.pop("site_scroll_target", None) if is_home else None
    if target_id:
        scroll_to_anchor(target_id)

    st.markdown(
        """
        <style>
        html {scroll-behavior:smooth; scroll-padding-top:100px; font-family:Inter,"Segoe UI",sans-serif;}
        .block-container {max-width:1280px; padding-top:6rem !important;}
        [data-testid="stSidebarNav"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stHeader"] {display:none !important;}
        .st-key-site-navigation {
            position:fixed; top:0; left:50%; transform:translateX(-50%); z-index:1000;
            box-sizing:border-box; width:min(100%,1280px); padding:10px 24px;
            color:#f8fafc; background:rgba(11,16,38,.96); font-family:Inter,"Segoe UI",sans-serif;
            border-bottom:1px solid rgba(255,255,255,.1); backdrop-filter:blur(14px);
        }
        .st-key-site-navigation [data-testid="stHorizontalBlock"] {align-items:center; gap:10px;}
        .st-key-site-navigation button {
            min-height:40px; padding:7px 8px; border:0 !important; border-radius:9px;
            background:transparent !important; box-shadow:none !important;
            color:#f8fafc !important; font-size:14px; font-weight:550; white-space:nowrap;
        }
        .st-key-site-navigation button:hover {color:#c084fc !important; border:0 !important;}
        .st-key-nav_brand button {justify-content:flex-start; font-size:16px; font-weight:700;}
        .st-key-nav_demo button {background:linear-gradient(100deg,#9333ea,#7c3aed) !important; font-weight:700;}
        .st-key-nav_demo button:hover {color:#fff !important; filter:brightness(1.08);}
        .st-key-nav_login button {border:1px solid #a78bfa !important;}
        .st-key-nav_logout button {border:1px solid #a78bfa !important;}
        @media (max-width: 900px) {
            .st-key-site-navigation {padding:8px 12px;}
            .st-key-site-navigation button {font-size:12px; padding:6px 3px;}
            .st-key-nav_brand button {font-size:14px;}
        }
        @media (max-width: 650px) {
            .block-container {padding-top:10rem !important;}
            .st-key-site-navigation {left:0; transform:none; width:100%; padding:8px;}
            .st-key-site-navigation [data-testid="stHorizontalBlock"] {gap:4px;}
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_light_page_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {background:#f8f7ff; color:#11152d;}
        .stApp h1, .stApp h2, .stApp h3, .stApp label,
        .stApp [data-testid="stWidgetLabel"] p {color:#11152d !important;}
        .stApp [data-testid="stCaptionContainer"] {color:#55566b !important;}
        .stApp [data-testid="stVerticalBlockBorderWrapper"] {
            background:#fff !important; border-color:#e8e2fa !important; border-radius:16px;
        }
        .stApp [data-testid="stFileUploaderDropzone"] {
            background:#fff !important; border:1px dashed #bda7ed !important;
        }
        .stApp [data-testid="stFileUploaderDropzone"] * {color:#34344a !important;}
        .stApp [data-testid="stFileUploaderDropzone"] button {
            background:#7c3aed !important; border-color:#7c3aed !important; color:#fff !important;
        }
        .stApp input, .stApp textarea {
            color:#11152d !important; background:#fff !important;
        }
        .stApp button[kind="primary"] {
            background:linear-gradient(100deg,#9333ea,#7c3aed) !important;
            border-color:transparent !important; color:#fff !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
