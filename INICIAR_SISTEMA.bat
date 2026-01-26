@echo off
chcp 65001 >nul
title CENTRAL DE COMANDO V13 ENTERPRISE

echo ==========================================
echo 🤖 ROBO TRADER V13 - ENTERPRISE EDITION
echo ==========================================
echo.
echo Autor: Franklin & Gemini
echo Status: ARQUITETURA HIBRIDA (IA + WEB + HFT)
echo.

cd /d "%~dp0"

echo 📢 PREPARANDO INICIALIZACAO...
echo Pressione qualquer tecla para LIGAR OS MOTORES...
pause >nul
cls

:: PASSO 1: O CÉREBRO (AGORA CEREBRO_IA.PY)
echo 1. 🧠 CEREBRO IA (GPT-4 + DUCKDUCKGO)
echo    -> Lendo noticias da Web...
echo    -> Lendo historico de trades...
echo    -> Definindo estrategia do dia...
start "1. CEREBRO IA (ESTRATEGISTA)" cmd /k "python cerebro_ia.py"
timeout /t 5 >nul

:: PASSO 2: O OPERADOR (V13)
echo.
echo 2. 🤖 ROBO TRADER V13 (OPERADOR)
echo    -> Conectando no MT5...
echo    -> Iniciando Loop HFT...
echo    -> Gravando aprendizado em CSV...
start "2. ROBO TRADER V13 (HFT)" cmd /k "python robo_trader.py"
timeout /t 3 >nul

:: PASSO 3: O RELATÓRIO (VISUAL)
echo.
echo 3. 📊 DASHBOARD STREAMLIT
echo    -> Carregando graficos...
echo    -> 🔗 Link: http://localhost:8501
start "3. DASHBOARD" cmd /k "streamlit run painel.py"
timeout /t 3 >nul

echo.
echo ==========================================
echo ✅ SISTEMA ONLINE E OPERANTE!
echo ==========================================
echo.
echo 📝 COMO USAR:
echo    • Janela 1 (Cerebro): Rode novamente se quiser atualizar a estrategia.
echo    • Janela 2 (Robo): Deixe aberta para operar.
echo    • Janela 3 (Painel): Use para ver o lucro.
echo.
echo 🗑️ ARQUIVOS OBSOLETOS (Pode apagar da pasta):
echo    - monitor_noticias.py
echo    - aprendizado_ia.py
echo.
echo ⏳ Esta janela fechara em 15 segundos...
timeout /t 15 >nul
exit