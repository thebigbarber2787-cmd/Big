# Barbearia do Luan — Sistema de Cadastro com Laboratório de Segurança

Projeto de estudo em Python que constrói, etapa por etapa, um sistema de cadastro de clientes para uma barbearia fictícia. Cada etapa adiciona um conceito de segurança ou robustez sobre a anterior, seguindo a trilha do **OWASP Top 10** e culminando na integração com um **SIEM real (Wazuh)**.

## Versões consolidadas

- **`app.py`** — versão desktop (Tkinter + SQLite): cadastro de clientes com mascaramento de telefone e consultas parametrizadas.
- **`app_web.py`** — versão web (Flask + SQLite): mesma lógica de cadastro, com login, bloqueio após tentativas, proteção CSRF e registro de acessos em log.

## Etapas do laboratório

| Arquivo | Conceito trabalhado |
|---|---|
| `etapa1_validacao_entrada.py` | Validação de entrada em formulário |
| `etapa2_usuario_senha.py` | Login básico — senhas em texto puro **de propósito**, como exemplo do que não fazer |
| `etapa3_usuario_bloqueado.py` | Bloqueio de conta após tentativas falhas |
| `etapa4_dados_mascarados.py` | Mascaramento de dados sensíveis (telefone) |
| `etapa5_tratamento_erros.py` | Tratamento de erros com try/except |
| `etapa6_sql_seguro.py` | SQL seguro com consultas parametrizadas (anti SQL Injection) |
| `etapa7_monitoramento_deteccao.py` | Monitoramento e detecção (Blue Team) — OWASP A09 |
| `etapa8_csrf.py` | Proteção CSRF com Flask-WTF |
| `etapa_9_control_acess.py` | Controle de acesso (OWASP A01) |
| `etapa_10_security_misconfiguration.py` | Configuração segura (OWASP A05) |
| `etapa_11_dependencias_desatualizadas.py` | Dependências desatualizadas (OWASP A06) |
| `docs/etapa13_integracao_siem_wazuh.md` | Logging de segurança padronizado com ingestão no Wazuh |

## Monitoramento com Wazuh

- `analisador_log.py` — detecta IPs com volume suspeito de requisições no log de acessos.
- `simular_ataque.py` — gera tráfego de teste para validar a detecção.
- `wazuh/local_decoder.xml` e `wazuh/local_rules.xml` — decoder e regras customizadas do Wazuh para os eventos da aplicação.
- `relatorio_incidente_01.md` — relatório de troubleshooting de um incidente de reconexão do agente Wazuh.

## Jarvis (assistente de voz)

`jarvis.py` é o núcleo de um assistente pessoal por voz em português: ouve comandos, conversa com um modelo de linguagem, usa ferramentas para agir no computador e pede confirmação por voz antes de executar comandos no terminal. Os módulos de voz e ferramentas (`voz.py`, `tools.py`) fazem parte da versão local do projeto.

## Como executar

```bash
pip install -r requirements.txt
python gerar_chave.py   # gera a chave local usada pela aplicação (não versionada)
python app.py           # versão desktop
python app_web.py       # versão web em http://localhost:5000
```

O banco `clientes.db` é criado automaticamente na primeira execução.

## Notas de segurança

- A chave `chave_secreta.key`, o banco de dados e os logs são artefatos locais e **não são versionados** (ver `.gitignore`). Cada instalação gera a própria chave com `gerar_chave.py`.
- As credenciais presentes nas etapas 2 e 3 são fictícias e existem apenas para demonstrar, de forma didática, o risco de senhas em texto puro antes da correção nas etapas seguintes.
