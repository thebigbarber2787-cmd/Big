"""
Importa o acervo real a partir da planilha CSV da cliente.

Uso:
    python importar_acervo.py                     # lê ../modelo-acervo-carina.csv
    python importar_acervo.py caminho/acervo.csv  # lê outro CSV
    python importar_acervo.py --indexar           # importa e já gera as impressões CLIP

O CSV precisa das colunas:
    referencia,nome,preco_aluguel,cor,tamanhos,categorias,foto1,foto2,foto3,foto4,observacoes

As fotos devem estar na pasta fotos/ com os nomes indicados nas colunas
foto1..foto4 (ex.: 1390C-1.jpg). Peças com foto faltando são importadas
mesmo assim, mas o relatório final lista o que falta — foto sem arquivo
não entra na busca até o arquivo chegar.

Este script usa só a biblioteca padrão: dá para importar o acervo mesmo
antes de instalar o torch/CLIP. A indexação (--indexar) é a única parte
que precisa das dependências do requirements.txt.
"""

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

BASE = Path(__file__).parent
DB = BASE / "acervo.db"
PASTA_FOTOS = BASE / "fotos"
CSV_PADRAO = BASE.parent / "modelo-acervo-carina.csv"

COLUNAS_OBRIGATORIAS = {"referencia", "nome"}


def conectar() -> sqlite3.Connection:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def criar_banco(conn: sqlite3.Connection) -> None:
    conn.executescript((BASE / "schema.sql").read_text(encoding="utf-8"))


def parse_preco(texto: str):
    """Aceita '379.90', '379,90' e 'R$ 379,90'. Vazio vira None."""
    texto = (texto or "").strip().replace("R$", "").strip()
    if not texto:
        return None
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def importar(caminho_csv: Path) -> dict:
    if not caminho_csv.exists():
        sys.exit(f"CSV não encontrado: {caminho_csv}")

    with caminho_csv.open(newline="", encoding="utf-8-sig") as f:
        leitor = csv.DictReader(f)
        colunas = {c.strip() for c in (leitor.fieldnames or [])}
        faltando = COLUNAS_OBRIGATORIAS - colunas
        if faltando:
            sys.exit(f"Colunas obrigatórias faltando no CSV: {sorted(faltando)}")
        linhas = list(leitor)

    conn = conectar()
    criar_banco(conn)

    resumo = {"pecas": 0, "fotos_ok": 0, "fotos_faltando": [], "linhas_ignoradas": []}
    for numero, linha in enumerate(linhas, start=2):  # linha 1 = cabeçalho
        referencia = (linha.get("referencia") or "").strip()
        nome = (linha.get("nome") or "").strip()
        if not referencia or not nome:
            resumo["linhas_ignoradas"].append(f"linha {numero}: sem referência ou nome")
            continue
        if "substituir" in nome.lower() or "apagar" in (linha.get("observacoes") or "").lower():
            resumo["linhas_ignoradas"].append(
                f"linha {numero}: linha de exemplo ({referencia}) — apague do CSV"
            )
            continue

        conn.execute(
            """
            INSERT INTO pecas (referencia, nome, preco, cor, tamanhos, categorias, descricao)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(referencia) DO UPDATE SET
                nome = excluded.nome, preco = excluded.preco, cor = excluded.cor,
                tamanhos = excluded.tamanhos, categorias = excluded.categorias,
                descricao = excluded.descricao
            """,
            (
                referencia,
                nome,
                parse_preco(linha.get("preco_aluguel", "")),
                (linha.get("cor") or "").strip() or None,
                (linha.get("tamanhos") or "").strip() or None,
                (linha.get("categorias") or "").strip() or None,
                (linha.get("observacoes") or "").strip() or None,
            ),
        )
        peca_id = conn.execute(
            "SELECT id FROM pecas WHERE referencia = ?", (referencia,)
        ).fetchone()["id"]
        resumo["pecas"] += 1

        for coluna in ("foto1", "foto2", "foto3", "foto4"):
            arquivo = (linha.get(coluna) or "").strip()
            if not arquivo:
                continue
            if (PASTA_FOTOS / arquivo).exists():
                conn.execute(
                    "INSERT OR IGNORE INTO fotos (peca_id, caminho) VALUES (?, ?)",
                    (peca_id, arquivo),
                )
                resumo["fotos_ok"] += 1
            else:
                resumo["fotos_faltando"].append(f"{referencia}: {arquivo}")

    conn.commit()
    conn.close()
    return resumo


def main():
    parser = argparse.ArgumentParser(description="Importa o acervo do CSV para o banco")
    parser.add_argument("csv", nargs="?", default=str(CSV_PADRAO), help="caminho do CSV")
    parser.add_argument(
        "--indexar", action="store_true", help="gerar as impressões CLIP após importar"
    )
    args = parser.parse_args()

    resumo = importar(Path(args.csv))
    print(f"Peças importadas/atualizadas: {resumo['pecas']}")
    print(f"Fotos encontradas e cadastradas: {resumo['fotos_ok']}")
    if resumo["fotos_faltando"]:
        print("\nFotos citadas no CSV mas AUSENTES da pasta fotos/ (não entram na busca):")
        for item in resumo["fotos_faltando"]:
            print(f"  - {item}")
    if resumo["linhas_ignoradas"]:
        print("\nLinhas ignoradas:")
        for item in resumo["linhas_ignoradas"]:
            print(f"  - {item}")

    if args.indexar:
        from busca_visual import indexar_acervo

        n = indexar_acervo()
        print(f"\nIndexação CLIP: {n} foto(s) nova(s) indexada(s).")
    else:
        print("\nPróximo passo: python busca_visual.py   (gera as impressões digitais)")


if __name__ == "__main__":
    main()
