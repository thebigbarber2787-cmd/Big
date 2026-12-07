from flask import Flask, request
import sqlite3
from datetime import datetime
from markupsafe import escape
from flask_wtf.csrf import CSRFProtect
import secrets
from flask_wtf.csrf import generate_csrf
from flask import session, redirect, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from cryptography.fernet import Fernet

with open("chave_secreta.key", "rb") as f:
    chave = f.read()
fernet = Fernet(chave)

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
csrf = CSRFProtect(app)


@app.after_request
def adicionar_headers_seguranca(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


ADMIN_USUARIO = "luan"
ADMIN_SENHA_HASH = "scrypt:32768:8:1$A0bDnaHtCJYpwARS$854711414d4fbb2366e6c834cbbba4b9e9e67fa24b52868eb6909d1f5da9bcd882b91f64c5288d37e75753d9739c49c891c99ae94d7744d9579bafa1268ce460"
MAX_TENTATIVAS = 3
tentativas_erradas = 0
bloqueado = False


def registrar_evento_seguranca(tipo_evento, detalhes):
    with open("wazuh/acessos.log", "a", newline="") as log:
        ip = request.remote_addr
        agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log.write(
            f"BARBEARIA - {agora} - IP: {ip} - EVENTO {tipo_evento} - {detalhes}\n"
        )


def mascarar_telefone(telefone):
    numeros = "".join(c for c in telefone if c.isdigit())
    if len(numeros) <= 4:
        return numeros
    return "*" * (len(numeros) - 4) + numeros[-4:]


def contem_payload_suspeito(texto):
    padroes = ["<script", "onerror=", "0nload=", "javascript:", "<img", "<svg"]
    texto_lower = texto.lower()
    return any(p in texto_lower for p in padroes)


@app.route("/login", methods=["GET", "POST"])
def login():
    global tentativas_erradas, bloqueado

    mensagem_erro = ""

    if request.method == "POST":
        if bloqueado:
            mensagem_erro = "Conta bloqueada. Tente novamente mais tarde."
        else:
            usuario = request.form.get("usuario", "")
            senha = request.form.get("senha", "")

            login_valido = usuario == ADMIN_USUARIO and check_password_hash(
                ADMIN_SENHA_HASH, senha
            )

            if login_valido:
                tentativas_erradas = 0
                session["admin_logado"] = True
                registrar_evento_seguranca(
                    "LOGIN_SUCESSO", f"usuario autenticado: {usuario}"
                )
                return redirect(url_for("cadastro"))
            else:
                tentativas_erradas += 1
                registrar_evento_seguranca(
                    "LOGIN_FALHO", f"usuario tentando: {usuario}"
                )

                if tentativas_erradas >= MAX_TENTATIVAS:
                    bloqueado = True
                    mensagem_erro = "Conta bloqueada apos muitas tentaivas."
                    registrar_evento_seguranca(
                        "CONTA_BLOQUEADA", f"apos {MAX_TENTATIVAS} tentativas"
                    )
                else:
                    restantes = MAX_TENTATIVAS - tentativas_erradas
                    mensagem_erro = f"Usuario ou senha incorretos. Tentativas restantes: {restantes}"

    return f"""
    <html>
    <body style="font-family: Arial; max-width: 400px; margin: 40px auto;">
        <h2>Login - Barbearia do Luan</h2>        
        <p style="color: red;">{mensagem_erro}</p>
        <form method="POST">
             <input type="hidden" name="csrf_token" value="{generate_csrf()}">
             Usuario: <input type="text" name="usuario"><br><br>
             Senha: <input type="password" name="senha"><br><br>
            <button type="submit">Login</button>
        </form>
    </body>
    </html>
    """


@app.route("/logout")
def logout():
    registrar_evento_seguranca("LOGOUT", "usuario encerrou sessao")
    session.pop("admin_logado", None)
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
def cadastro():
    if not session.get("admin_logado"):
        registrar_evento_seguranca(
            "ACESSO_NAO_AUTORIZADO", "tentativa de acesso sem login"
        )
        return redirect(url_for("login"))

    registrar_evento_seguranca("ACESSO_AUTORIZADO", f"metodo: {request.method}")

    conexao = sqlite3.connect("clientes.db")
    cursor = conexao.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY AUTOINCREMENT,  nome TWXT NOT NULL, telefone TEXT NOT NULL)"
    )
    conexao.commit()

    mensagem = ""

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        telefone = request.form.get("telefone", "").strip()

        if nome and telefone:
            if contem_payload_suspeito(nome) or contem_payload_suspeito(telefone):
                registrar_evento_seguranca(
                    "PAYLOAD_SUSPEITO", f"nome='{nome}' telefone='{telefone}'"
                )
                mensagem = "Entrada invalida detectada. Cadastro nao realizado."
            else:
                telefone_criptografado = fernet.encrypt(telefone.encode()).decode()
                cursor.execute(
                    "INSERT INTO clientes (nome, telefone) VALUES (?, ?)",
                    (nome, telefone_criptografado),
                )
                conexao.commit()
                mensagem = "Cliente cadastrado com sucesso!"
    cursor.execute("SELECT nome, telefone FROM clientes")
    todos = cursor.fetchall()
    conexao.close()

    lista_html = ""
    for c_nome, c_telefone in todos:
        try:
            telefone_real = fernet.decrypt(c_telefone.encode()).decode()
        except Exception:
            telefone_real = c_telefone
    telefone_exibido = mascarar_telefone(telefone_real)
    lista_html += f"<li>{escape(c_nome)} - {escape(telefone_exibido)}</li>"

    return f"""
<html>
<body style="font-family: Arial; max-width: 400px; margin: 40px auto;">
    <h2>Cadastro de Cliente - Barbearia do luan</h2>
    <p style+"color: green;">{mensagem}</p>
    <form method="POST">
        <input type="hidden" name="csrf_token" value="{generate_csrf()}">
        Nome: <input type="text" name="nome"><br><br>
        telefone: <input type="text" name="telefone"><br><br>
        <button type="submit">Cadastrar</button>
    </form>
    <h3>Clientes cadastrados:</h3>
    <ul>{lista_html}</ul>
</body>
</html>
"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
