import streamlit as st
import pandas as pd
import json
import os
import time
import plotly.express as px
from datetime import datetime

# ==============================================================================
# ⚙️ CONFIGURAÇÃO DA PÁGINA
# ==============================================================================
st.set_page_config(
    page_title="Central de Comando V13",
    page_icon="🦅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Atualização Automática
if 'last_update' not in st.session_state:
    st.session_state['last_update'] = time.time()

if time.time() - st.session_state['last_update'] > 10:
    st.session_state['last_update'] = time.time()
    st.rerun()

# ==============================================================================
# 📂 CARREGAMENTO DE DADOS
# ==============================================================================
PATH = "dashboard/"
ARQ_HIST = f"{PATH}historico_trades.json"
ARQ_POS = f"{PATH}posicoes_abertas.json"
ARQ_CONF = f"{PATH}config_robo.json"
ARQ_SENT = f"{PATH}sentimento_mercado.json"
ARQ_RPG = f"{PATH}perfil_trader.json"

def load_json(filepath):
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except: return None
    return None

def save_json(filepath, data):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

# ==============================================================================
# 🎨 SIDEBAR (CONFIGURAÇÕES)
# ==============================================================================
st.sidebar.title("🎛️ Controle Operacional")

# Status
st.sidebar.markdown("---")
heartbeat = load_json(f"{PATH}heartbeat.json")
status = "OFFLINE 🔴"
if heartbeat:
    try:
        delta = (datetime.now() - datetime.fromisoformat(heartbeat['timestamp'])).total_seconds()
        if delta < 15: status = "ONLINE 🟢 (V13.5)"
        else: status = "DESCONECTADO ⚠️"
    except: pass
st.sidebar.header(f"Status: {status}")

# Formulário
st.sidebar.markdown("### ⚙️ Ajuste Fino")
config_atual = load_json(ARQ_CONF) or {"modo": "AUTO", "risco": 1.5}

with st.sidebar.form("filtros_tecnicos"):
    modo = st.selectbox("Modo de Operação", ["AUTO", "PAUSADO", "ZERAR TUDO"], index=0 if config_atual.get('modo') == 'AUTO' else 1)
    risco = st.slider("Risco por Trade (%)", 0.5, 5.0, float(config_atual.get('risco', 1.5)), 0.1)
    
    st.markdown("---")
    st.markdown("### 🧠 Inteligência IA")
    rsi_compra = st.slider("RSI Compra (<)", 10, 50, int(config_atual.get('rsi_min', 30)))
    rsi_venda = st.slider("RSI Venda (>)", 50, 90, int(config_atual.get('rsi_max', 70)))
    
    submitted = st.form_submit_button("💾 SALVAR ALTERAÇÕES")
    
    if submitted:
        nova_conf = config_atual.copy()
        nova_conf.update({'modo': modo, 'risco': risco, 'rsi_min': rsi_compra, 'rsi_max': rsi_venda})
        save_json(ARQ_CONF, nova_conf)
        st.success("Configuração salva!")
        time.sleep(1)
        st.rerun()

# ==============================================================================
# 🏠 DASHBOARD PRINCIPAL
# ==============================================================================

# 1. RPG
rpg = load_json(ARQ_RPG)
if rpg:
    cols = st.columns([1, 4])
    with cols[0]: st.image("https://cdn-icons-png.flaticon.com/512/4712/4712109.png", width=80)
    with cols[1]:
        st.title(f"Trader Level {rpg.get('level', 1)} - {rpg.get('titulo', 'Iniciante')}")
        st.progress(rpg.get('xp_atual', 0) / rpg.get('xp_proximo_level', 100))
        st.caption(f"XP: {rpg.get('xp_atual',0)} / {rpg.get('xp_proximo_level',100)}")

st.markdown("---")

# 2. Sentimento (CORREÇÃO DO KEYERROR AQUI)
sentimento = load_json(ARQ_SENT)
if sentimento:
    # Usamos .get() para evitar o crash se a chave não existir
    vies = sentimento.get('sentimento_geral', 'NEUTRO').upper()
    resumo = sentimento.get('resumo', 'Aguardando análise...')
    conf = sentimento.get('confianca', 0)
    
    if "POSITIVO" in vies:
        st.success(f"🧠 **IA Otimista:** {resumo}")
    elif "NEGATIVO" in vies:
        st.error(f"🧠 **IA Pessimista:** {resumo}")
    else:
        st.info(f"🧠 **IA Neutra:** {resumo}")
        
    st.caption(f"Viés: {vies} (Confiança: {conf*100:.0f}%)")
else:
    st.warning("⚠️ Aguardando primeira análise do Cérebro IA...")

# 3. Métricas
trades = load_json(ARQ_HIST)
posicoes = load_json(ARQ_POS)

c1, c2, c3, c4 = st.columns(4)
lucro, num_trades, tx_acerto = 0.0, 0, 0.0

if trades:
    df = pd.DataFrame(trades)
    # Filtro simples de data
    hoje = datetime.now().strftime('%Y-%m-%d')
    df_hj = df[df['timestamp'].str.contains(hoje)] if not df.empty else df
    
    if not df_hj.empty:
        lucro = df_hj['resultado'].sum()
        num_trades = len(df_hj)
        wins = len(df_hj[df_hj['resultado'] > 0])
        tx_acerto = (wins/num_trades)*100 if num_trades > 0 else 0

c1.metric("Lucro Hoje", f"R$ {lucro:.2f}", delta_color="normal")
c2.metric("Trades", num_trades)
c3.metric("Acertos", f"{tx_acerto:.1f}%")
c4.metric("Posições", len(posicoes) if posicoes else 0)

# 4. Posições e Gráfico
st.subheader("🔴 Mercado em Tempo Real")
if posicoes:
    st.dataframe(pd.DataFrame(posicoes)[['ativo', 'tipo', 'volume', 'lucro']], use_container_width=True)
else:
    st.info("Sniper aguardando oportunidade...")

st.subheader("📈 Performance")
if trades:
    df = pd.DataFrame(trades)
    if not df.empty:
        df['acumulado'] = df['resultado'].cumsum()
        st.plotly_chart(px.line(df, x='timestamp', y='acumulado', title="Curva de Patrimônio"), use_container_width=True)