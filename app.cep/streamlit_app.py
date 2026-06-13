"""
Streamlit entry point for Rail Haulage Engineering Calculator

This app uses the same Flask backend internally and exposes it on Streamlit's
`/api/*` routes so the HTML frontend can talk to the backend with relative URLs.
"""

import os
import sys
from pathlib import Path

import streamlit as st
from streamlit.starlette import App
from starlette.middleware.wsgi import WSGIMiddleware
from starlette.routing import Route

# Add paths for module imports
project_root = Path(__file__).resolve().parent
rail_gui_path = project_root / 'rail_gui'

rail_gui_path_str = str(rail_gui_path)
project_root_str = str(project_root)

if rail_gui_path_str not in sys.path:
    sys.path.insert(0, rail_gui_path_str)
if project_root_str not in sys.path:
    sys.path.insert(0, project_root_str)

from server import app as flask_app

# Mount the Flask backend inside Streamlit on /api and /api/{path}
flask_asgi = WSGIMiddleware(flask_app)
api_routes = [
    Route(
        "/api",
        flask_asgi,
        methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    ),
    Route(
        "/api/{path:path}",
        flask_asgi,
        methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    ),
]

app = App(__file__, routes=api_routes)

# Set page config
st.set_page_config(
    page_title="Rail Haulage Engineering Calculator",
    page_icon="🚂",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Find the HTML file
possible_html_names = [
    'rail_haulage_calculator_2.html',
    'rail_haulage_calculator.html'
]
html_path = None
for filename in possible_html_names:
    candidate = rail_gui_path / filename
    if candidate.exists():
        html_path = candidate
        break

if html_path is None:
    for root, dirs, files in os.walk(project_root):
        for filename in possible_html_names:
            if filename in files:
                html_path = Path(root) / filename
                break
        if html_path is not None:
            break

if html_path is None or not html_path.exists():
    st.error("❌ HTML file not found")
    st.stop()

with open(html_path, 'r', encoding='utf-8') as f:
    html_content = f.read()

st.success("✅ Streamlit frontend and backend are mounted together on /api")
st.components.v1.html(html_content, height=1200, scrolling=True)

with st.sidebar:
    st.markdown("### 📋 Help")
    st.markdown("""
    - Select a module from the left menu
    - Fill in input parameters
    - Click **Calculate** to see results
    """)

    if st.checkbox("Show debug info"):
        st.write(f"HTML file: {html_path}")
        st.write("Backend route: /api")



