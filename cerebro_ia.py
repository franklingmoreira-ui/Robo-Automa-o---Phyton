"""
🧠 CÉREBRO IA CENTRAL (V3.3 - ROBUST SEARCH)
Função: Varre a internet com DELAY para evitar bloqueio e garante dados.
"""
import os
import json
import time
import pandas as pd
from openai import OpenAI
from datetime import datetime
from dotenv import load_dotenv
from duckduckgo_search import DDGS

# Carrega chaves
load_dotenv("chave.env")
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key else None

class CerebroCentral:
    def __init__(self):
        self.path_ia = "dados_ia/"
        self.dataset = f"{self.path_ia}dataset_treino.csv"
        self.arq_config = "dashboard/config_robo.json"
        self.arq_sentimento = "dashboard/sentimento_mercado.json"

    def buscar_noticias_agressivo(self):
        print("\n🌍 [WEB] Iniciando varredura (Modo Seguro com Delay)...")
        termos = [
            "Ibovespa hoje notícias",
            "Dólar hoje tendência",
            "Petrobras Vale notícias mercado",
            "Economia Brasil hoje morning call"
        ]
        
        noticias_coletadas = []
        
        try:
            with DDGS() as ddgs:
                for termo in termos:
                    print(f"   🔎 Pesquisando: '{termo}'...")
                    
                    # Tenta busca Brasil
                    results = list(ddgs.text(termo, region='br-pt', max_results=3))
                    
                    # Se falhar, tenta busca global
                    if not results:
                        print("      -> Sem resultados BR, tentando global...")
                        results = list(ddgs.text(termo, max_results=3))

                    if results:
                        for r in results:
                            # Limpa o texto para economizar tokens
                            body = r['body'][:200] if 'body' in r else ""
                            manchete = f"MANCHETE: {r['title']} -> {body}"
                            if manchete not in noticias_coletadas:
                                noticias_coletadas.append(manchete)
                    
                    # PAUSA CRÍTICA ANTI-BLOQUEIO
                    time.sleep(2)
            
            total = len(noticias_coletadas)
            print(f"✅ VARREDURA COMPLETA: {total} manchetes encontradas.")
            
            if total == 0:
                print("⚠️ Aviso: Busca retornou vazio. Usando dados de backup.")
                return "Mercado financeiro hoje: Cenário de incerteza padrão. Sem notícias recentes capturadas."
                
            return "\n".join(noticias_coletadas)
            
        except Exception as e:
            print(f"⚠️ Erro na pesquisa web: {e}")
            return "Erro na busca. Assuma mercado neutro/lateral."

    def processar_inteligencia(self):
        print("\n🧠 [CÉREBRO] Processando Inteligência de Mercado...")
        
        if not client:
            print("\n❌ ERRO: Verifique seu arquivo 'chave.env'.")
            return

        # 1. Coleta Notícias
        resumo_noticias = self.buscar_noticias_agressivo()
        
        # 2. Coleta Dados Técnicos
        dados_tecnicos = "Sem histórico suficiente."
        if os.path.exists(self.dataset):
            try:
                df = pd.read_csv(self.dataset)
                if not df.empty:
                    ultimos = df.tail(30)
                    acerto = len(ultimos[ultimos['resultado_xp']>0]) / len(ultimos) * 100
                    media_rsi = ultimos['rsi'].mean()
                    dados_tecnicos = f"Histórico Recente: {len(ultimos)} trades. Taxa Acerto: {acerto:.1f}%. Média RSI: {media_rsi:.1f}."
            except: pass

        print(f"\n🤖 [GPT-4o Mini] Analisando contexto...")

        prompt = f"""
        Você é o Gestor de Risco do Robô.
        
        1. NOTÍCIAS REAIS (WEB):
        {resumo_noticias}
        
        2. PERFORMANCE DO ROBÔ:
        {dados_tecnicos}
        
        DECISÃO DO DIA:
        Analise o sentimento das notícias.
        - Se for CAOS/QUEDA -> Risco Baixo (1-2%), RSI Conservador.
        - Se for ALTA/EUPHORIA -> Risco Alto (3-5%), RSI Agressivo.
        - Se for NEUTRO/SEM DADOS -> Risco Médio (2-3%).

        SAÍDA JSON:
        {{
            "analise": "Resumo em 1 frase do que você leu.",
            "sentimento": {{ "geral": "POSITIVO"|"NEGATIVO"|"NEUTRO", "resumo": "..." }},
            "config": {{ "risco": (float), "rsi_min": (int), "rsi_max": (int) }}
        }}
        """

        try:
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            raw_content = resp.choices[0].message.content
            # Limpeza cirúrgica do JSON
            content = raw_content.replace("```json", "").replace("```", "").strip()
            
            decisao = json.loads(content)
            self._aplicar_mudancas(decisao)
        except Exception as e:
            print(f"❌ Erro GPT: {e}")
            print(f"Conteúdo recebido: {raw_content if 'raw_content' in locals() else 'Nada'}")

    def _aplicar_mudancas(self, decisao):
        os.makedirs("dashboard", exist_ok=True)
        
        # Salva Sentimento
        with open(self.arq_sentimento, 'w', encoding='utf-8') as f:
            json.dump(decisao['sentimento'], f, indent=2)
            
        # Lê Config Atual e Atualiza
        config_atual = {}
        if os.path.exists(self.arq_config):
            with open(self.arq_config, 'r') as f: config_atual = json.load(f)
        
        config_atual.update(decisao['config'])
        
        with open(self.arq_config, 'w', encoding='utf-8') as f:
            json.dump(config_atual, f, indent=2)

        print("\n🔥 ESTRATÉGIA DEFINIDA:")
        print(f"📰 Análise: {decisao['analise']}")
        print(f"⚙️ Novo Risco: {decisao['config']['risco']}%")
        print("==================================================")

if __name__ == "__main__":
    CerebroCentral().processar_inteligencia()