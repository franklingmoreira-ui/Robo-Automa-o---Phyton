"""
🤖 ROBO TRADER V13.4 - ENTERPRISE (VOLUME FIX)
Autor: Franklin & Gemini
Status: ONLINE (Correção do Erro 10014 - Lote Mínimo de Ações)
"""

import sys
import os
import json
import time
import logging
import pandas as pd
import numpy as np
from datetime import datetime
import MetaTrader5 as mt5

# ==============================================================================
# ⚙️ CONFIGURAÇÃO
# ==============================================================================
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        os.system('chcp 65001 > nul')
    except: pass

class Config:
    MODO_SIMULADO = False
    META_LUCRO_DIA = 200.00
    LIMIT_PERDA_DIA = -300.00
    RISCO_MAX_POR_TRADE = 0.015 # 1.5% (Conservador)
    
    # LOTE PADRÃO PARA AÇÕES (NÃO MEXER AQUI SE FOR B3)
    LOTE_ACOES = 100.0
    
    PATH_DASH = "dashboard/"
    PATH_IA = "dados_ia/"
    
    ARQ_CONFIG = f"{PATH_DASH}config_robo.json"
    ARQ_SENTIMENTO = f"{PATH_DASH}sentimento_mercado.json"
    ARQ_HISTORICO = f"{PATH_DASH}historico_trades.json"
    ARQ_ESTATISTICAS = f"{PATH_DASH}estatisticas_diarias.json"
    ARQ_POSICOES = f"{PATH_DASH}posicoes_abertas.json"
    ARQ_HEARTBEAT = f"{PATH_DASH}heartbeat.json"
    ARQ_RPG = f"{PATH_DASH}perfil_trader.json"
    ARQ_DATASET = f"{PATH_IA}dataset_treino.csv"
    
    MAGIC_NUMBER = 20260127
    TIMEFRAME = mt5.TIMEFRAME_M5
    
    SETORES = {
        "bancario": ["ITUB4", "BBDC4", "BBAS3"],
        "industrial": ["VALE3", "WEGE3", "GGBR4"],
        "energia": ["PETR4", "PRIO3"],
        "varejo": ["MGLU3", "VIIA3"],
        "geral": ["WING26", "WDOG26", "PETR4"]
    }

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s', datefmt='%H:%M:%S', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger("RoboV13.4")

# ==============================================================================
# CÉREBRO DE APRENDIZADO
# ==============================================================================
class SistemaAprendizado:
    def __init__(self):
        self.arquivo_rpg = Config.ARQ_RPG
        self.arquivo_ia = Config.ARQ_DATASET
        self.dados_rpg = self._carregar_rpg()
        os.makedirs(Config.PATH_IA, exist_ok=True)
        
        if not os.path.exists(self.arquivo_ia):
            df = pd.DataFrame(columns=["data", "ativo", "acao", "preco", "rsi", "tendencia", "resultado_xp"])
            df.to_csv(self.arquivo_ia, index=False)

    def _carregar_rpg(self):
        os.makedirs(Config.PATH_DASH, exist_ok=True)
        if os.path.exists(self.arquivo_rpg):
            try:
                with open(self.arquivo_rpg, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except: pass
        return {"level": 1, "xp_atual": 0, "xp_proximo_level": 100, "total_trades": 0, "titulo": "Aprendiz"}

    def registrar_aprendizado(self, trade_info, indicadores):
        self.dados_rpg["xp_atual"] += 10
        self.dados_rpg["total_trades"] += 1
        if self.dados_rpg["xp_atual"] >= self.dados_rpg["xp_proximo_level"]:
            self.dados_rpg["level"] += 1
            self.dados_rpg["xp_atual"] = 0
            self.dados_rpg["xp_proximo_level"] = int(self.dados_rpg["xp_proximo_level"] * 1.5)
        self._salvar_rpg()

        novo_dado = {
            "data": datetime.now().isoformat(),
            "ativo": trade_info['ativo'],
            "acao": trade_info['tipo'],
            "preco": trade_info['preco'],
            "rsi": indicadores['rsi'],
            "tendencia": indicadores['tendencia'],
            "resultado_xp": 10
        }
        try:
            df = pd.DataFrame([novo_dado])
            df.to_csv(self.arquivo_ia, mode='a', header=False, index=False)
        except: pass
        return self.dados_rpg

    def _salvar_rpg(self):
        try:
            with open(self.arquivo_rpg, 'w', encoding='utf-8') as f:
                json.dump(self.dados_rpg, f, indent=2)
        except: pass

# ==============================================================================
# INTEGRAÇÃO & ESTATÍSTICAS
# ==============================================================================
class DashboardIntegration:
    def __init__(self):
        os.makedirs(Config.PATH_DASH, exist_ok=True)
        
    def _salvar_atomico(self, dados, filepath):
        try:
            temp = filepath + ".tmp"
            with open(temp, 'w', encoding='utf-8') as f:
                json.dump(dados, f, indent=2, default=str)
            for i in range(10):
                try: os.replace(temp, filepath); return
                except: time.sleep(0.1)
        except: pass

    def update_dashboard(self, trade_data=None, positions=None):
        if trade_data: self._save_append(trade_data, Config.ARQ_HISTORICO)
        if positions is not None: self._save_pos(positions)
            
    def update_heartbeat(self, status="RUNNING"):
        self._salvar_atomico({"status": status, "timestamp": datetime.now().isoformat()}, Config.ARQ_HEARTBEAT)

    def _save_append(self, item, filepath):
        l = []
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r') as f: l = json.load(f)
            except: pass
        l.append(item)
        if len(l) > 100: l = l[-100:]
        self._salvar_atomico(l, filepath)

    def _save_pos(self, positions):
        l = []
        if positions:
            for p in positions:
                l.append({
                    "ativo": p.symbol,
                    "tipo": "COMPRA" if p.type==0 else "VENDA",
                    "volume": float(p.volume),
                    "preco_entrada": float(p.price_open),
                    "preco_atual": float(p.price_current),
                    "lucro": float(p.profit),
                    "ticket": int(p.ticket),
                    "time": datetime.now().isoformat()
                })
        self._salvar_atomico(l, Config.ARQ_POSICOES)

class Estatisticas:
    def __init__(self, dash):
        self.dash = dash; self.trades=0; self.lucro=0.0; self.perda=0.0; self.data=datetime.now().date(); self.last_trade={}
    def registrar_trade(self, res, ativo):
        if datetime.now().date() != self.data: self.__init__(self.dash)
        self.trades+=1
        self.last_trade[ativo] = datetime.now()
        self.dash._salvar_atomico({"lucro_hoje": self.lucro - self.perda, "trades_hoje": self.trades}, Config.ARQ_ESTATISTICAS)
    def verificar_limites(self): return {"pode": True, "saldo": 0}
    def cooldown(self, ativo): return (datetime.now() - self.last_trade.get(ativo, datetime.min)).total_seconds() < 120

class AnaliseTecnica:
    @staticmethod
    def obter_dados(ativo):
        try:
            rates = mt5.copy_rates_from_pos(ativo, Config.TIMEFRAME, 0, 200)
            if rates is None: return {"erro": "Sem dados"}
            df = pd.DataFrame(rates)
            c = df['close']
            df['ema20'] = c.ewm(span=20).mean()
            delta = c.diff()
            gain = (delta.where(delta>0,0)).rolling(14).mean()
            loss = (-delta.where(delta<0,0)).rolling(14).mean()
            df['rsi'] = 100 - (100/(1+(gain/loss)))
            df['atr'] = (df['high']-df['low']).rolling(14).mean()
            l = df.iloc[-1]
            tend = "ALTA" if l['close'] > l['ema20'] else "BAIXA"
            return {"preco": float(l['close']), "rsi": float(l['rsi']), "atr": float(l['atr']), "tendencia": tend, "erro": None}
        except: return {"erro": "Calc Error"}

class Estrategia:
    @staticmethod
    def validar(acao, tec):
        score = 0
        if (acao=="COMPRA" and tec['tendencia']=="ALTA") or (acao=="VENDA" and tec['tendencia']=="BAIXA"): score+=50
        if (acao=="COMPRA" and tec['rsi'] < 60) or (acao=="VENDA" and tec['rsi'] > 40): score+=50
        return score >= 100
    
    @staticmethod
    def dimensoes(acao, preco, atr, ativo):
        atr = preco*0.01 if atr==0 else atr
        
        # --- DEFINIÇÃO INTELIGENTE DE LOTE ---
        lote = Config.LOTE_ACOES # Começa assumindo que é ação (100)
        
        # Se for Futuros (WIN/WDO), o lote é 1
        if any(x in ativo for x in ["WIN", "WDO", "IND", "DOL"]):
            lote = 1.0
        
        # --- DEFINIÇÃO DE STOP LOSS / TAKE PROFIT ---
        casas_decimais = 2
        step = 0.01
        
        if "WDO" in ativo or "DOL" in ativo: # Dólar
            step = 0.5
            casas_decimais = 1
        elif "WIN" in ativo or "IND" in ativo: # Índice
            step = 5.0
            casas_decimais = 0
        
        def round_step(val, step): return round(val / step) * step

        sl_raw = preco - 2*atr if acao=="COMPRA" else preco + 2*atr
        tp_raw = preco + 3*atr if acao=="COMPRA" else preco - 3*atr
        
        sl = round_step(sl_raw, step)
        tp = round_step(tp_raw, step)
        
        dist_min = step * 2
        if abs(preco - sl) < dist_min: sl = preco - dist_min if acao=="COMPRA" else preco + dist_min
        if abs(preco - tp) < dist_min: tp = preco + dist_min if acao=="COMPRA" else preco - dist_min
        
        return float(lote), round(sl, casas_decimais), round(tp, casas_decimais)

# ==============================================================================
# ROBÔ PRINCIPAL
# ==============================================================================
class RoboEnterprise:
    def __init__(self):
        self.dash = DashboardIntegration()
        self.stats = Estatisticas(self.dash)
        self.tec = AnaliseTecnica()
        self.strat = Estrategia()
        self.learning = SistemaAprendizado()
        self.last_ia = ""; self.config_cache_time = 0

    def start(self):
        if not mt5.initialize(): return
        logger.info("🔥 ROBO V13.4 - VOLUME CORRIGIDO (AÇÕES=100 / FUTUROS=1)")
        os.makedirs(Config.PATH_IA, exist_ok=True)
        try:
            while True: self.loop(); time.sleep(1)
        except KeyboardInterrupt: mt5.shutdown()

    def ler_config_painel(self):
        try:
            if os.path.exists(Config.ARQ_CONFIG):
                mtime = os.path.getmtime(Config.ARQ_CONFIG)
                if mtime > self.config_cache_time:
                    with open(Config.ARQ_CONFIG, 'r') as f: conf = json.load(f)
                    if conf.get('modo') == 'PAUSADO': logger.warning("⏸️ PAUSADO"); return False
                    self.config_cache_time = mtime
                    logger.info(f"⚙️ Config Atualizada: Risco={conf.get('risco')}%")
        except: pass
        return True

    def loop(self):
        self.dash.update_heartbeat("RUNNING")
        if not self.ler_config_painel(): self.dash.update_heartbeat("PAUSED"); time.sleep(1); return
        self.dash.update_dashboard(positions=mt5.positions_get())
        
        acao = "NEUTRO"
        if os.path.exists(Config.ARQ_SENTIMENTO):
            try:
                with open(Config.ARQ_SENTIMENTO,'r',encoding='utf-8') as f:
                    ia = json.load(f)
                    if "POSITIVO" in ia.get('sentimento_geral',''): acao = "COMPRA"
                    elif "NEGATIVO" in ia.get('sentimento_geral',''): acao = "VENDA"
            except: pass
        if acao == "NEUTRO": acao = "COMPRA"

        alvos = Config.SETORES['bancario'] + Config.SETORES['energia'] + Config.SETORES['geral']
        for ativo in alvos: self.operar(ativo, acao)

    def operar(self, ativo, acao):
        if self.stats.cooldown(ativo): return
        
        tec = self.tec.obter_dados(ativo)
        if tec['erro']: return

        if not self.strat.validar(acao, tec):
            print(f"👀 {ativo} | RSI: {tec['rsi']:.1f} -> ⏳")
            return
        
        lote, sl, tp = self.strat.dimensoes(acao, tec['preco'], tec['atr'], ativo)
        
        if not Config.MODO_SIMULADO:
            req = {
                "action": mt5.TRADE_ACTION_DEAL, "symbol": ativo, "volume": lote,
                "type": mt5.ORDER_TYPE_BUY if acao=="COMPRA" else mt5.ORDER_TYPE_SELL,
                "price": tec['preco'], "sl": sl, "tp": tp, "magic": Config.MAGIC_NUMBER, "comment": "V13-AI"
            }
            res = mt5.order_send(req)
            if res.retcode == mt5.TRADE_RETCODE_DONE:
                logger.info(f"🚀 ORDEM: {ativo} {acao} | Lote: {lote} | RSI: {tec['rsi']:.1f}")
                self.dash.update_dashboard(trade_data={"timestamp": datetime.now().isoformat(), "ativo": ativo, "tipo": acao, "volume": lote, "resultado": 0.0})
                self.stats.registrar_trade(0, ativo)
                perfil = self.learning.registrar_aprendizado({"ativo": ativo, "tipo": acao, "preco": tec['preco']}, {"rsi": tec['rsi'], "tendencia": tec['tendencia']})
                logger.info(f"🎓 XP GANHO! Level {perfil['level']} ({perfil['xp_atual']}/{perfil['xp_proximo_level']})")
            else:
                if res.retcode != 10004:
                    logger.error(f"❌ Erro MT5 {ativo} ({res.retcode}): {res.comment}")

if __name__ == "__main__":
    bot = RoboEnterprise()
    bot.start()