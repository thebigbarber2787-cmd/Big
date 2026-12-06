# Laboratório SOC com Wazuh SIEM

Laboratório prático de monitoramento de segurança usando o Wazuh como SIEM, criado para estudar a rotina de um analista SOC júnior: coleta de logs, geração de alertas, triagem e documentação de incidentes.

## O que o laboratório cobre

- Instalação e configuração do Wazuh Manager e agentes
- Coleta e normalização de logs de endpoints
- Regras de detecção e níveis de severidade de alertas
- Triagem de alertas: falso positivo x evento relevante
- Documentação de incidentes simulados com linha do tempo e ações tomadas

## Estudos de caso (em construção)

| Incidente simulado | Descrição | Status |
|---|---|---|
| Tentativas de login repetidas | Detecção e análise de força bruta em SSH | 🔄 Documentando |
| Alteração de arquivo sensível | Monitoramento de integridade (FIM) | 🔄 Documentando |
| Processo suspeito | Execução anômala detectada pelo agente | 🔄 Documentando |

## Próximos passos

- [ ] Publicar capturas e evidências dos alertas
- [ ] Adicionar playbooks de triagem N1
- [ ] Integrar regras baseadas em CIS Controls

*Parte do meu sprint de estudos de cibersegurança durante as férias da faculdade.*
