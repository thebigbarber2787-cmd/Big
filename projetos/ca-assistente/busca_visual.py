"""
Núcleo da busca visual: gera "impressões digitais" (embeddings CLIP)
das fotos e encontra as peças mais parecidas com uma foto enviada.

Uso típico:
    from busca_visual import indexar_acervo, buscar
    indexar_acervo()                      # uma vez, após cadastrar as fotos
    resultados = buscar("print.jpg")      # top 5 peças parecidas
"""

import io
import sqlite3
from pathlib import Path

import numpy as np
import open_clip
import torch
from PIL import Image

BASE = Path(__file__).parent
DB = BASE / "acervo.db"
PASTA_FOTOS = BASE / "fotos"

_modelo = None
_preprocess = None


def _carregar_modelo():
    """Carrega o CLIP uma única vez (baixa os pesos na primeira execução)."""
    global _modelo, _preprocess
    if _modelo is None:
        _modelo, _, _preprocess = open_clip.create_model_and_transforms(
            "ViT-B-32", pretrained="laion2b_s34b_b79k"
        )
        _modelo.eval()
    return _modelo, _preprocess


def embedding_de_imagem(imagem: Image.Image) -> np.ndarray:
    """Transforma uma imagem PIL num vetor normalizado de 512 números."""
    modelo, preprocess = _carregar_modelo()
    tensor = preprocess(imagem.convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        vetor = modelo.encode_image(tensor)
    vetor = vetor / vetor.norm(dim=-1, keepdim=True)
    return vetor.cpu().numpy().astype(np.float32)[0]


def conectar() -> sqlite3.Connection:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def criar_banco() -> None:
    conn = conectar()
    conn.executescript((BASE / "schema.sql").read_text(encoding="utf-8"))
    conn.commit()
    conn.close()


def indexar_acervo() -> int:
    """Gera o embedding de toda foto cadastrada que ainda não tem um.

    Fotos cujo arquivo não existe (ou está corrompido) são puladas com
    aviso, sem derrubar o servidor — elas entram na busca quando o
    arquivo for colocado na pasta fotos/.
    """
    conn = conectar()
    pendentes = conn.execute(
        "SELECT id, caminho FROM fotos WHERE embedding IS NULL"
    ).fetchall()
    indexadas = 0
    for foto in pendentes:
        caminho = PASTA_FOTOS / foto["caminho"]
        if not caminho.exists():
            print(f"[aviso] foto cadastrada sem arquivo, pulando: {foto['caminho']}")
            continue
        try:
            vetor = embedding_de_imagem(Image.open(caminho))
        except Exception as erro:
            print(f"[aviso] não consegui ler {foto['caminho']}: {erro}")
            continue
        conn.execute(
            "UPDATE fotos SET embedding = ? WHERE id = ?",
            (vetor.tobytes(), foto["id"]),
        )
        indexadas += 1
    conn.commit()
    conn.close()
    return indexadas


def buscar(fonte, top_k: int = 5) -> list[dict]:
    """
    Recebe o caminho de uma imagem ou os bytes dela e devolve as
    `top_k` peças mais parecidas, com o melhor score de cada peça.
    """
    if isinstance(fonte, (bytes, bytearray)):
        imagem = Image.open(io.BytesIO(fonte))
    else:
        imagem = Image.open(fonte)
    alvo = embedding_de_imagem(imagem)

    conn = conectar()
    linhas = conn.execute(
        """
        SELECT p.id, p.referencia, p.nome, p.preco, p.cor, p.tamanhos,
               p.categorias, f.caminho, f.embedding
        FROM fotos f JOIN pecas p ON p.id = f.peca_id
        WHERE f.embedding IS NOT NULL AND p.ativa = 1
        """
    ).fetchall()
    conn.close()

    melhor_por_peca: dict[int, dict] = {}
    for linha in linhas:
        vetor = np.frombuffer(linha["embedding"], dtype=np.float32)
        score = float(np.dot(alvo, vetor))  # cosseno: 1 = idêntico
        atual = melhor_por_peca.get(linha["id"])
        if atual is None or score > atual["score"]:
            melhor_por_peca[linha["id"]] = {
                "peca_id": linha["id"],
                "referencia": linha["referencia"],
                "nome": linha["nome"],
                "preco": linha["preco"],
                "cor": linha["cor"],
                "tamanhos": linha["tamanhos"],
                "categorias": linha["categorias"],
                "foto": linha["caminho"],
                "score": round(score, 4),
            }

    resultados = sorted(
        melhor_por_peca.values(), key=lambda r: r["score"], reverse=True
    )
    return resultados[:top_k]


if __name__ == "__main__":
    criar_banco()
    n = indexar_acervo()
    print(f"Banco pronto. {n} foto(s) indexada(s).")
