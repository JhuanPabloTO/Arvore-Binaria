@echo off
REM Abre a pasta deste arquivo e inicia a pagina web do estoque
cd /d %~dp0
py -m streamlit run estoque.py
pause
