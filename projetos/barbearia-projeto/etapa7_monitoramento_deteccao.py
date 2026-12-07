"""
ETAPA 7 - Monitoramento e Deteccao (Blue Team)
OWASP Top 10 - A09 (Security Logging and Monitoring Failures)

O QUE FOI FEITO:
- Configurado agente Wazuh na VM para monitorar o sistema
- Criado analisador_log.py para detectar IPs suspeitos em acessos.log
- Registrado incidente de reconexao do agente (ver relatorio_incidente_01.md)

ARQUIVOS RELACIONADOS:
- analisador_log.py
- wazuh/acessos.log
- relatorio_incidente_01.md (detalhes do troubleshooting)

STATUS: Concluido
"""