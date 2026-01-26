"""
INICIADOR DO SISTEMA COMPLETO
Autor: [Seu Nome]
Data: 20/01/2026
"""

import subprocess
import threading
import time
import sys
import os

def executar_comando(comando, nome, diretorio=None):
    """Executa um comando em um thread separado"""
    print(f"🚀 Iniciando {nome}...")
    
    try:
        if diretorio:
            os.chdir(diretorio)
        
        processo = subprocess.Popen(
            comando,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True
        )
        
        # Lê a saída em tempo real
        def ler_saida():
            for linha in iter(processo.stdout.readline, ''):
                if linha.strip():
                    print(f"[{nome}] {linha.strip()}")
        
        threading.Thread(target=ler_saida, daemon=True).start()
        
        return processo
        
    except Exception as e:
        print(f"❌ Erro ao iniciar {nome}: {e}")
        return None

def main():
    print("\n" + "="*60)
    print("🤖 SISTEMA DE TRADING INTELIGENTE - INICIALIZAÇÃO")
    print("="*60)
    
    processos = []
    
    try:
        # 1. MONITOR DE NOTÍCIAS (IA)
        print("\n1️⃣  Iniciando Monitor de Notícias...")
        p1 = executar_comando("python monitor_noticias_v3.py", "MONITOR")
        if p1:
            processos.append(("Monitor", p1))
        
        # Aguarda 10 segundos para o monitor iniciar
        print("⏳ Aguardando inicialização do monitor (10s)...")
        time.sleep(10)
        
        # 2. ANALISADOR TÉCNICO
        print("\n2️⃣  Iniciando Analisador Técnico...")
        p2 = executar_comando("python analisador_mercado.py", "ANALISADOR")
        if p2:
            processos.append(("Analisador", p2))
        
        # Aguarda 5 segundos
        time.sleep(5)
        
        # 3. DASHBOARD STREAMLIT (em thread separada)
        print("\n3️⃣  Iniciando Dashboard Streamlit...")
        print("📊 Dashboard estará disponível em: http://localhost:8501")
        
        # Streamlit precisa rodar no thread principal ou em separado
        def iniciar_dashboard():
            try:
                subprocess.run(["streamlit", "run", "dashboard_streamlit.py", "--server.headless", "true"])
            except Exception as e:
                print(f"❌ Erro no dashboard: {e}")
        
        dashboard_thread = threading.Thread(target=iniciar_dashboard, daemon=True)
        dashboard_thread.start()
        
        print("\n" + "="*60)
        print("✅ SISTEMA INICIADO COM SUCESSO!")
        print("="*60)
        print("\n📊 COMPONENTES ATIVOS:")
        print("   • 🧠 Monitor de Notícias (IA)")
        print("   • 📈 Analisador Técnico")
        print("   • 📊 Dashboard Streamlit")
        print("\n🔗 ACESSO:")
        print("   • Dashboard: http://localhost:8501")
        print("   • Logs: Verifique os arquivos na pasta 'logs/'")
        print("\n🛑 Para parar: Pressione Ctrl+C")
        print("="*60 + "\n")
        
        # Mantém o programa rodando
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Parando sistema...")
        
        # Para todos os processos
        for nome, processo in processos:
            print(f"⏹️  Parando {nome}...")
            try:
                processo.terminate()
                processo.wait(timeout=5)
            except:
                pass
        
        print("✅ Sistema finalizado com segurança.")
        
    except Exception as e:
        print(f"\n💥 Erro crítico: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
    