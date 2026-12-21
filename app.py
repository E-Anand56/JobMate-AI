import streamlit as st

from landing_page import render_landing_page
from site_ui import render_navigation


st.set_page_config(
    page_title="JobMate AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)

render_navigation(is_home=True)
render_landing_page()
