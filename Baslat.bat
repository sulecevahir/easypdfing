@echo off
title EveryPDFing - Baslatiliyor...
echo ==============================================
echo   EveryPDFing - PDF Istasyonu Baslatiliyor...
echo ==============================================
echo.
cd /d "%~dp0"
py -3.13 -m streamlit run app.py
pause

