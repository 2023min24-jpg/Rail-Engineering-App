"""
Rail Haulage Engineering Calculator - Launcher
Runs the HTML frontend via Flask from the root directory.
"""

import os
import sys
import webbrowser

# Get project root and rail_gui directory paths
project_root = os.path.dirname(os.path.abspath(__file__))
rail_gui_path = os.path.join(project_root, 'rail_gui')

# Add paths to sys.path for imports (don't use os.chdir)
if rail_gui_path not in sys.path:
    sys.path.insert(0, rail_gui_path)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import the Flask server app from server.py at project root
from server import app

if __name__ == "__main__":
    host = '127.0.0.1'
    port = 5000
    url = f'http://{host}:{port}/'
    print(f'Starting Rail Haulage Calculator web UI at {url}')
    webbrowser.open(url, new=2)
    app.run(host=host, port=port)

