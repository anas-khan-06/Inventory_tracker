@echo off
title InvenTrack — Running
color 0B
cls

echo ============================================================
echo   InvenTrack - Inventory Management System
echo ============================================================
echo.
echo   Starting server...
echo   Open your browser and go to:
echo.
echo       http://127.0.0.1:8000/inventory/
echo.
echo   Login: admin / admin123
echo.
echo   Press CTRL+C to stop the server.
echo ============================================================
echo.

cd /d "%~dp0"
python manage.py runserver

pause
