import MetaTrader5 as mt5

# Tenta iniciar a comunicação com o MT5 que já está aberto
if not mt5.initialize():
    print("❌ Falha ao conectar. O MetaTrader 5 está aberto?")
else:
    # Busca as informações da conta logada
    conta = mt5.account_info()
    
    if conta is not None:
        print("-" * 30)
        print("✅ CONEXÃO ESTABELECIDA!")
        print(f"Login: {conta.login}")
        print(f"Saldo: R$ {conta.balance:.2f}")
        print(f"Corretora: {conta.company}")
        print("-" * 30)
    else:
        print("❌ Conectado ao terminal, mas não logado em uma conta.")

    # Encerra a conexão com o Python
    mt5.shutdown()
    