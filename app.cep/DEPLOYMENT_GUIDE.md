# Streamlit Deployment Guide

## Problem
When deploying to Streamlit Cloud, the application was failing with:
```
FileNotFoundError: [Errno 2] No such file or directory: '/workspaces/Rail-Engineering-Calculator/rail_gui'
```

## Root Cause
1. `run_app.py` was using `os.chdir()` which doesn't work reliably in container environments
2. Import paths were hardcoded and not relative to the script location
3. The Flask app structure needed adjustment for Streamlit's execution model

## Solution

### For Local Development (Desktop Flask App)
Run: `python run_app.py`
This will start the Flask server and open the browser at http://localhost:5000

### For Streamlit Cloud Deployment
In your Streamlit Cloud settings, set the **Main file path** to: `streamlit_app.py`

## Changes Made

### 1. Fixed `run_app.py`
- Removed `os.chdir()` calls (unreliable in containers)
- Used `os.path.dirname(os.path.abspath(__file__))` for project root detection
- Added both project root and rail_gui to `sys.path` using insert instead of chdir

### 2. Updated `server.py`
- Fixed imports to work from project root
- Dynamically added rail_gui to sys.path
- Imported calculation functions explicitly for better error handling

### 3. Created `streamlit_app.py`
- New entry point specifically for Streamlit Cloud
- Properly handles directory paths in container environment
- Displays the HTML interface through Streamlit's components

## Deployment Steps

1. **Ensure all files are committed to GitHub:**
   - `streamlit_app.py` (new file)
   - `run_app.py` (updated)
   - `server.py` (updated)
   - `rail_gui/` directory (all files)

2. **Add Streamlit to requirements (if deploying to Streamlit Cloud):**
   Create or update `requirements.txt` at project root:
   ```
   customtkinter>=5.0
   matplotlib>=3.5.0
   numpy>=1.21.0
   openpyxl>=3.0
   fpdf2>=2.7.0
   flask>=3.0.0
   flask-cors>=3.0.0
   streamlit>=1.28.0
   ```

3. **In Streamlit Cloud settings:**
   - Repository: your GitHub repo URL
   - Branch: main (or your default branch)
   - Main file path: `streamlit_app.py`

4. **Deploy and test**

## Testing Locally

Before deploying to Streamlit:

```bash
# Test Flask app
python run_app.py

# Test Streamlit app
streamlit run streamlit_app.py
```

## Troubleshooting

If you still see import errors:
1. Check that `rail_gui/` directory exists in the repo root
2. Verify `calculations.py` is in the `rail_gui/` directory
3. Ensure all module files are committed to GitHub
4. Check Streamlit deployment logs for the full error traceback
