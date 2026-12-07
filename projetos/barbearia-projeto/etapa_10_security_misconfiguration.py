"""
ETAPA 10 - Security Misconfiguration
OWASP Top 10 - A05

O QUE FOI FEITO:
1. Confirmado debug=False no app.run() - modo debug desativado
   evita exposicao de informacoes sensiveis e execucao remota
   de codigo em caso de erro

2. Adicionados headers de seguranca HTTP via @app.after_request:
   - X-Content-Type-Options: nosniff
     (impede o navegador de "adivinhar" tipo de arquivo)
   - X-Frame-Options: DENY
     (impede que o site seja carregado em iframe de outro site,
     protegendo contra clickjacking)
   - X-XSS-Protection: 1; mode=block
     (camada extra de protecao contra XSS refletido)
   - Referrer-Policy: strict-origin-when-cross-origin
     (limita informacao de URL enviada ao sair do site)

TESTADO EM: 16/08/2026
RESULTADO: Headers confirmados via DevTools (aba Network >
Response Headers) em todas as respostas do servidor.
"""
