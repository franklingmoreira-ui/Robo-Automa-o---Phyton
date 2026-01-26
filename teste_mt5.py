import MetaTrader5 as mt5
import sys
import time

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

print("🔍 INICIANDO DIAGNÓSTICO MT5...")
print("--------------------------------")

# 1. Tenta Inicializar
if not mt5.initialize():
    print(f"❌ ERRO: MT5 falhou ao iniciar.")
    print(f"🔧 Código do erro: {mt5.last_error()}")
    print("DICA: Verifique se o MetaTrader 5 está instalado corretamente.")
else:
    print("✅ SUCESSO: Conexão com MT5 estabelecida!")
    
    # 2. Informações da Conta
    conta = mt5.account_info()
    if conta:
        print(f"👤 Conta: {conta.login}")
        print(f"💰 Saldo: R$ {conta.balance:.2f}")
        print(f"🪙 Alavancagem: 1:{conta.leverage}")
        
        if conta.trade_allowed:
            print("✅ Permissão de Trading: OK")
        else:
            print("❌ Permissão de Trading: NEGADA (Verifique se logou com senha de investidor)")
            
        if conta.trade_expert:
            print("✅ Botão AlgoTrading: LIGADO")
        else:
            print("❌ Botão AlgoTrading: DESLIGADO (Ative o botão 'Algo Trading' no MT5)")
    
    # 3. Teste de Ativos
    print("\n🔍 Testando Visibilidade de Ativos:")
    ativos_teste = ["PETR4", "VALE3", "WING26", "WDOG26"] # Exemplos
    
    for ativo in ativos_teste:
        selecionado = mt5.symbol_select(ativo, True)
        if selecionado:
            tick = mt5.symbol_info_tick(ativo)
            preco = tick.last if tick else "Sem preço"
            print(f"  ✅ {ativo}: Visível (Preço: {preco})")
        else:
            print(f"  ❌ {ativo}: Não encontrado (Adicione na 'Observação de Mercado' do MT5)")

    mt5.shutdown()

print("--------------------------------")
print("Diagnóstico Finalizado. Pressione Enter para sair.")
input()
