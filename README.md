Robô de Automação & Trader (Python + IA)
Este projeto é um ecossistema de automação desenvolvido para monitoramento de mercado e execução de estratégias de trading utilizando inteligência artificial. O sistema integra análise de dados em tempo real, dashboards interativos e monitoramento de notícias para tomada de decisão.

🚀 Funcionalidades Principais
Cérebro IA: Processamento de sinais e tomada de decisão baseada em lógica de inteligência artificial (cerebro_ia.py).

Execução MT5: Integração direta com a API do MetaTrader 5 para operações automatizadas (robo_trader.py).

Dashboard em Tempo Real: Painel interativo construído com Streamlit para visualização de métricas e performance (painel.py).

Monitoramento de Notícias: Script dedicado para análise de sentimento e eventos do mercado (monitor_noticias.py).

Logs & Auditoria: Sistema completo de registros para depuração e acompanhamento de operações (logs/).

🛠️ Tecnologias Utilizadas
Linguagem: Python 3.x.

Bibliotecas: Pandas, Streamlit, MetaTrader5 e OpenAI API.

Versionamento: Git & GitHub.

📖 Como Executar
Certifique-se de ter as dependências instaladas e as chaves de API configuradas no arquivo .env (não incluído por segurança).

Inicie o Robô Trader:

Bash
python robo_trader.py
Abra o Painel de Controle (Dashboard):

Bash
streamlit run painel.py
Inicie o Monitor de Notícias:

Bash
python monitor_noticias.py
