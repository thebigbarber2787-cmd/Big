"""
ETAPA 9 - Controle de Acesso (Broken Access Control)
OWASP Top 10 - A01

O QUE FOI FEITO:
- Rota "/" (formulario de cadastro e lista de clientes) protegida
  por autenticacao via session do Flask
- Criada rota /login com formulario de usuario e senha
- Senha do admin armazenada como hash (scrypt via werkzeug.security),
  nunca em texto puro
- Bloqueio apos 3 tentativas erradas (reaproveitado da logica testada
  na etapa 3, agora adaptado para o ambiente web)
- Criada rota /logout para encerrar a sessao

IMPLEMENTACAO:
1. session["admin_logado"] = True ao logar com sucesso
2. Toda rota sensivel verifica session.get("admin_logado") antes
   de exibir dados
3. Se nao autenticado, redirect automatico para /login

OBSERVACAO IMPORTANTE:
Nesta versao de estudo, o hash da senha e gerado dinamicamente
a cada execucao via generate_password_hash("1234") direto no
codigo. Em um cenario real de producao, a senha jamais ficaria
hardcoded no codigo-fonte - ficaria em variavel de ambiente ou
gerenciador de segredos, e o hash seria fixo em banco de dados.

TESTADO EM: 16/08/2026
RESULTADO: Acesso a "/" bloqueado sem login (redirect 302),
login funcionando com usuario/senha corretos, cadastro de
cliente funcionando normalmente apos autenticacao.
"""