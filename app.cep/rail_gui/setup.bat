@echo off
REM Rail Haulage Engineering Calculator - Windows Setup Script
REM This script installs all required Python dependencies

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  Rail Haulage Engineering Calculator - Setup              ║
echo ║  Installing dependencies...                               ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Install required packages
echo Installing customtkinter...
pip install customtkinter

echo Installing matplotlib...
pip install matplotlib

echo Installing numpy...
pip install numpy

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  Setup complete!                                           ║
echo ║  Run the application with:  python main.py               ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

pause
