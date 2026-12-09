"""
Servidor da Ca — assistente virtual da Carina Mendes Trajes.

Rodar com:  python app.py
Depois abrir:  http://127.0.0.1:8000

A página inicial simula o site da loja com o widget da Ca.
O mesmo widget (static/ca-widget.js) é o código que entra no WordPress.
"""

import re
import sqlite3
from pathlib import Path

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from busca_visual import buscar, criar_banco, indexar_acervo

BASE = Path(__file__).parent
DB = BASE / "acervo.db"

app = FastAPI(title="Ca — Assistente Virtual Carina Mendes Trajes")
app.mount("/fotos", StaticFiles(directory=BASE / "fotos"), name="fotos")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


@app.on_event("startup")
def iniciar():
    criar_banco()
    indexar_acervo()
    _criar_tabelas_ca()


def _criar_tabelas_ca():
    with sqlite3.connect(DB) as con:
        con.execute(
            """CREATE TABLE IF NOT EXISTS provas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referencia TEXT, nome TEXT, telefone TEXT,
                dia TEXT, horario TEXT, criado_em TEXT DEFAULT CURRENT_TIMESTAMP)"""
        )
        con.execute(
            """CREATE TABLE IF NOT EXISTS conversas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quem TEXT, texto TEXT, criado_em TEXT DEFAULT CURRENT_TIMESTAMP)"""
        )


@app.get("/")
def pagina_inicial():
    return FileResponse(BASE / "static" / "index.html")


# ---------------- catálogo ----------------

def _pecas():
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        linhas = con.execute(
            """SELECT p.*, (SELECT caminho FROM fotos WHERE peca_id = p.id ORDER BY id LIMIT 1) AS foto1
               FROM pecas p WHERE p.ativa = 1"""
        )
        return [dict(linha) for linha in linhas]


def _cartao(peca, similaridade=None):
    preco = peca.get("preco")
    return {
        "referencia": peca.get("referencia"),
        "nome": peca.get("nome"),
        "preco": f"R$ {preco:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if preco else "sob consulta",
        "tamanhos": peca.get("tamanhos") or "sob consulta",
        "foto": f"/fotos/{peca['foto1']}" if peca.get("foto1") else None,
        "similaridade": round(similaridade * 100) if similaridade is not None else None,
    }


@app.get("/api/catalogo")
def catalogo():
    return {"pecas": [_cartao(p) for p in _pecas()]}


# ---------------- busca por foto ----------------

@app.post("/api/buscar-foto")
async def buscar_foto(foto: UploadFile = File(...)):
    conteudo = await foto.read()
    try:
        resultados = buscar(conteudo, top_k=5)
    except Exception as erro:
        return JSONResponse({"erro": str(erro)}, status_code=400)
    por_ref = {p["referencia"]: p for p in _pecas()}
    cartoes = []
    for r in resultados:
        peca = por_ref.get(r["referencia"])
        if peca:
            cartoes.append(_cartao(peca, r.get("score")))
    return {"resultados": cartoes}


# ---------------- conversa ----------------

class Mensagem(BaseModel):
    texto: str
    ultima_referencia: str | None = None


CORES = ["azul", "verde", "vermelho", "roxo", "rosa", "preto", "branco", "dourado", "marsala", "lilás"]
OCASIOES = {"debutante": "debutantes", "15 anos": "debutantes", "madrinha": "madrinhas",
            "formanda": "formandas", "convidada": "convidadas", "terno": "ternos"}


def _registrar(quem, texto):
    with sqlite3.connect(DB) as con:
        con.execute("INSERT INTO conversas (quem, texto) VALUES (?, ?)", (quem, texto))


@app.post("/api/chat")
def chat(msg: Mensagem):
    texto = msg.texto.lower().strip()
    _registrar("cliente", msg.texto)
    pecas = _pecas()
    por_ref = {p["referencia"].lower(): p for p in pecas}

    def responder(resposta, cartoes=None, referencia=None):
        _registrar("ca", resposta)
        return {"resposta": resposta, "cartoes": cartoes or [], "referencia": referencia}

    # referência citada (ex.: "2028", "1810V")
    achada = re.search(r"\b(\d{4}[a-z]?|s-0\d)\b", texto)
    if achada and achada.group(1) in por_ref:
        p = por_ref[achada.group(1)]
        return responder(f"Achei! A Ref {p['referencia']} é o {p['nome']}, aluguel {_cartao(p)['preco']}. Quer que eu separe para você provar?",
                         [_cartao(p)], p["referencia"])

    # "quanto custa ele?" usa a memória da conversa
    if "quanto custa" in texto or "preço" in texto or "preco" in texto:
        if msg.ultima_referencia and msg.ultima_referencia.lower() in por_ref:
            p = por_ref[msg.ultima_referencia.lower()]
            return responder(f"Ele sai por {_cartao(p)['preco']} o aluguel. Quer agendar uma prova para ver de pertinho?",
                             [_cartao(p)], p["referencia"])
        return responder("Me fala a referência da peça (ex.: 2028) ou me manda uma foto dela que eu te passo o preço na hora.")

    # faixa de preço: "até 500"
    faixa = re.search(r"at[eé]\s*r?\$?\s*(\d+)", texto)
    if faixa:
        teto = float(faixa.group(1))
        opcoes = [p for p in pecas if p.get("preco") and p["preco"] <= teto]
        if opcoes:
            return responder(f"Tenho {len(opcoes)} peça(s) até R$ {teto:,.0f}. Olha essas:", [_cartao(p) for p in opcoes[:5]])
        return responder("Nessa faixa não tenho peça cadastrada agora, mas posso te mostrar as mais em conta do acervo. Quer?")

    # cor
    for cor in CORES:
        if cor in texto:
            opcoes = [p for p in pecas if cor in (p.get("cor") or "").lower()]
            if opcoes:
                return responder(f"Tem sim! Separei as peças em {cor} para você:", [_cartao(p) for p in opcoes[:5]])
            return responder(f"Em {cor} não tenho peça no acervo cadastrado ainda, mas me manda uma foto do modelo que você procura que eu comparo com o que temos.")

    # ocasião
    for termo, categoria in OCASIOES.items():
        if termo in texto:
            opcoes = [p for p in pecas if categoria in (p.get("categorias") or "").lower()]
            if opcoes:
                return responder("Separei as opções para essa ocasião:", [_cartao(p) for p in opcoes[:5]])

    if "prova" in texto or "provar" in texto or "agendar" in texto:
        ref = msg.ultima_referencia
        if ref:
            return responder(f"Perfeito! É a Ref {ref} que você viu agora há pouco, né? Me fala seu nome, WhatsApp, o dia e o horário que eu já deixo reservado.", referencia=ref)
        return responder("Claro! Me fala qual peça você quer provar (pode mandar a foto dela) e o dia/horário de preferência.")

    if "whatsapp" in texto or "vendedora" in texto or "humano" in texto:
        return responder("Vou te passar para a vendedora com todo o contexto da nossa conversa. Um instante!")

    return responder("Oi! Sou a Ca, da Carina Mendes Trajes. Posso te ajudar a achar uma peça: me manda uma foto do vestido que você procura, ou me fala a cor, a ocasião ou a referência.")


# ---------------- prova ----------------

class Prova(BaseModel):
    referencia: str
    nome: str
    telefone: str
    dia: str
    horario: str


@app.post("/api/prova")
def agendar_prova(prova: Prova):
    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT INTO provas (referencia, nome, telefone, dia, horario) VALUES (?, ?, ?, ?, ?)",
            (prova.referencia, prova.nome, prova.telefone, prova.dia, prova.horario),
        )
    return {"ok": True, "resumo": f"Prova da Ref {prova.referencia} para {prova.nome} em {prova.dia} às {prova.horario}."}


@app.get("/api/painel")
def painel():
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        provas = [dict(l) for l in con.execute("SELECT * FROM provas ORDER BY id DESC LIMIT 20")]
        conversas = [dict(l) for l in con.execute("SELECT * FROM conversas ORDER BY id DESC LIMIT 30")]
    return {"provas": provas, "conversas": conversas}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
