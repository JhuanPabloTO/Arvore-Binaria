@echo off
REM Abre a pasta deste arquivo e inicia o sistema web do estoque (so neste computador)
cd /d %~dp0
py -m streamlit run estoque.py --server.address localhost
pause
