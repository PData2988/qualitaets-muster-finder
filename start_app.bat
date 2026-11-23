@echo off
rem Qualitaets-Muster-Finder starten
rem - Doppelklick reicht, Browser oeffnet sich von selbst
rem - Beenden: dieses Fenster schliessen

rem in den Repo-Ordner wechseln (da wo diese Datei liegt)
cd /d "%~dp0"
title Qualitaets-Muster-Finder

rem python suchen, sonst Windows-Starter "py"
where python >nul 2>nul
if %errorlevel%==0 (
    python -m streamlit run app/app.py
) else (
    py -m streamlit run app/app.py
)

rem nur erreicht, wenn die App beendet wurde oder nicht starten konnte
echo.
echo App beendet oder Start fehlgeschlagen - Meldung oben lesen.
pause
