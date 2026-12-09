-- Banco de dados do app de busca visual (SQLite no MVP)
-- Cada peça tem metadados estruturados + fotos; cada foto tem uma
-- "impressão digital visual" (embedding CLIP) guardada como BLOB.

CREATE TABLE IF NOT EXISTS pecas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    referencia  TEXT NOT NULL UNIQUE,      -- ex.: '1390C'
    nome        TEXT NOT NULL,             -- ex.: 'Vestido Longo Roxo Evasê'
    preco       REAL,                      -- preço do aluguel (NULL = consultar)
    cor         TEXT,                      -- cor principal, ex.: 'roxo'
    tamanhos    TEXT,                      -- ex.: 'P,M,G,GG' ou '38,40,42'
    categorias  TEXT,                      -- ex.: 'madrinhas,convidadas'
    descricao   TEXT,
    ativa       INTEGER NOT NULL DEFAULT 1 -- 1 = disponível no acervo
);

CREATE TABLE IF NOT EXISTS fotos (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    peca_id   INTEGER NOT NULL REFERENCES pecas(id),
    caminho   TEXT NOT NULL,               -- arquivo dentro da pasta fotos/
    embedding BLOB,                        -- vetor CLIP (float32) da foto
    UNIQUE (peca_id, caminho)
);

CREATE INDEX IF NOT EXISTS idx_fotos_peca ON fotos(peca_id);
CREATE INDEX IF NOT EXISTS idx_pecas_ref ON pecas(referencia);
