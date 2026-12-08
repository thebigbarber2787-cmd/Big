# Projeto de portfólio — Detecção e resposta a incidentes em ambiente de pequeno negócio

**Autor:** Luan Fernando Fernandes Barreto — Analista de Suporte Técnico Júnior | Segurança da Informação Júnior
**Repositório:** github.com/thebigbarber2787-cmd/Big (publicar em `projetos/deteccao-resposta-soc.md`)

## O problema

Pequenos negócios dependem de sistemas online (agendamento, pagamentos, cadastro de clientes), mas raramente têm monitoramento de segurança. Um acesso indevido pode expor dados de clientes e interromper a operação sem que ninguém perceba.

## O que foi construído

Um laboratório de SOC (Security Operations Center) em escala reduzida:

1. **Coleta de logs com Wazuh SIEM** — agentes coletando eventos de autenticação, alterações e acessos de um ambiente de testes que simula a operação de um pequeno negócio.
2. **Regras de detecção** — alertas para: múltiplas tentativas de login, acesso fora do horário comercial, alterações em massa em cadastros, exportação de base de clientes e uso de perfil com permissão indevida.
3. **Playbook de resposta** — procedimento de triagem N1: classificar o alerta, coletar evidências, conter (encerrar sessão, bloquear usuário), escalar e registrar o incidente.
4. **Teste de segurança autorizado** — avaliação controlada de permissões e controles de acesso em uma operação real de pequeno negócio (com autorização formal do responsável), usando apenas dados de teste, seguida de relatório com achados e recomendações.

## Habilidades demonstradas

- Monitoramento e triagem de alertas SIEM (Wazuh)
- Análise de logs Windows/Linux e fundamentos de redes (TCP/IP, DNS, HTTP/S)
- Gestão de acessos e permissões (princípio do menor privilégio)
- Resposta a incidentes de primeiro nível e documentação
- Comunicação de risco em linguagem de negócio para não técnicos

## Resultados

- Detecção de cenários simulados de acesso indevido em menos de 1 minuto após o evento.
- Relatório de avaliação de segurança com recomendações práticas de baixo custo (senhas individuais, autenticação em dois fatores, revisão de permissões, rotina de conferência de acessos).

## Próximos passos

- Automatizar respostas com scripts em Python.
- Adicionar métricas de tempo de detecção e resposta (MTTD/MTTR).
- Evoluir o laboratório com MITRE ATT&CK como referência de técnicas de ataque e defesa.
