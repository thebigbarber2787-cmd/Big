"""
ETAPA 11 - Vulnerable and Outdated Components
OWASP Top 10 - A06

O QUE FOI FEITO:
1. Gerado requirements.txt com todas as dependencias do projeto
   via "pip freeze > requirements.txt"
2. Rodado scan de seguranca com Snyk Security (extensao VS Code)
   analisando as 18 bibliotecas listadas

DEPENDENCIAS PRINCIPAIS VERIFICADAS:
- Flask 3.1.3
- Flask-WTF 1.3.0
- Werkzeug 3.1.8
- Jinja2 3.1.6
- cryptography 50.0.0

RESULTADO DO SCAN:
0 vulnerabilidades encontradas (0 total, 0 new)
Organizacao: donbigluan-hash

OBSERVACAO:
Este scan deve ser repetido periodicamente, especialmente antes
de atualizar dependencias ou de tempos em tempos, ja que novas
vulnerabilidades podem ser descobertas em bibliotecas ja
instaladas mesmo sem mudanca de codigo.

TESTADO EM: 16/08/2026
RESULTADO: Nenhuma vulnerabilidade conhecida nas dependencias
atuais do projeto.
"""
