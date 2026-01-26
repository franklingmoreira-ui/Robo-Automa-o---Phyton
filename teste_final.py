import MetaTrader5 as mt5

# Inicializa o MT5 (ele vai usar a conta que já está logada aí)
if not mt5.initialize():
    print("❌ Falha ao conectar. Erro:", mt5.last_error())
else:
    conta = mt5.account_info()
    if conta:
        print(f"✅ CONECTADO COM SUCESSO!")
        print(f"Conta Logada: {conta.login}")
        print(f"Servidor: {conta.server}")
        print(f"Saldo Atual: R$ {conta.balance}")
    mt5.shutdown()
    