"""
ETAPA 8 - Protecao contra CSRF (Cross-Site Request Forgery)
OWASP Top 10 - A01/A08

O QUE E CSRF:
Um ataque onde um site malicioso engana o navegador da vitima
para enviar uma requisicao (ex: POST) para o nosso app sem o
usuario perceber, usando a sessao/cookies ja autenticados dele.

IMPLEMENTACAO:
1. Instalado flask-wtf (pip install flask-wtf)
2. Adicionado app.secret_key com valor aleatorio (secrets.token_hex)
3. Ativado CSRFProtect(app) - protege TODAS as rotas POST automaticamente
4. Adicionado token oculto no formulario HTML:
   <input type="hidden" name="csrf_token" value="{generate_csrf()}">

COMO FUNCIONA:
- A cada carregamento da pagina, um token unico e gerado
- Ao enviar o formulario, o Flask-WTF confere se o token bate
  com o da sessao do usuario
- Se nao bater (ou nao existir), a requisicao e rejeitada
  automaticamente com erro 400

TESTADO EM: 07/08/2026
RESULTADO: Cadastro funcionando normalmente com token valido
"""
