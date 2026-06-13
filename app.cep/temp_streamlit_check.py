import streamlit as st
import inspect
from streamlit.web.server.starlette.starlette_app import App
import starlette
print('streamlit version', st.__version__)
print('starlette version', starlette.__version__)
print('App init signature:', inspect.signature(App.__init__))
