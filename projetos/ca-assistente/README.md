# Ca — Assistente Virtual da Carina Mendes Trajes

Projeto da **Ca**, a assistente virtual da loja (na pegada da Lu da Magalu):
chat no site com **busca por foto**, respostas do catálogo, agendamento de
prova e painel da loja. Este é o código que roda no VS Code e, na
implantação, sobe para o servidor e entra no site WordPress da loja.

## Estrutura

```
ca-assistente/
├── app.py               # servidor (FastAPI): catálogo, chat, busca por foto, provas, painel
├── busca_visual.py      # motor de busca visual (CLIP + SQLite) — o mesmo do app da vendedora
├── importar_acervo.py   # importa peças de um CSV para o banco
├── lote1.csv            # acervo inicial (14 peças do lote 1 + Ref 2028/2029/2021)
├── fotos/               # fotos das peças
├── static/
│   ├── index.html       # página de teste da loja (simula o site)
│   ├── ca-widget.js     # o widget da Ca (é este arquivo que entra no WordPress)
│   └── ca-widget.css    # visual do widget
├── acervo.db            # banco SQLite (criado/atualizado ao rodar)
└── requirements.txt
```

## Como rodar no VS Code (Windows)

1. Abra esta pasta no VS Code (**Arquivo → Abrir Pasta** → `ca-assistente`).
2. Abra o terminal (**Terminal → Novo Terminal**) e crie o ambiente:

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process RemoteSigned
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Importe o acervo (uma vez):

```powershell
python importar_acervo.py lote1.csv --indexar
```

4. Suba a Ca:

```powershell
$env:HF_HUB_OFFLINE="1"
python app.py
```

5. Abra o navegador em **http://127.0.0.1:8000** e clique na Ca no canto
   inferior direito. Teste: envie a foto de um vestido da pasta `fotos`
   (ou um print do Instagram) e veja ela identificar a peça.

> Na primeira execução, o modelo CLIP é baixado (~600 MB). Depois, com
> `HF_HUB_OFFLINE=1`, roda sem internet.

## Como a Ca entra no site da loja (implantação)

1. O servidor (`app.py`) sobe numa VPS com HTTPS (ex.: `https://ca.carinamendestrajes.com.br`).
2. No WordPress, adiciona-se ao rodapé do site:

```html
<script>window.CA_API = "https://ca.carinamendestrajes.com.br";</script>
<script src="https://ca.carinamendestrajes.com.br/static/ca-widget.js"></script>
```

3. O catálogo passa a ser sincronizado do WooCommerce (foto, referência,
   preço); peça nova no site entra na Ca automaticamente.

## Endpoints principais

- `GET /api/catalogo` — peças do acervo
- `POST /api/buscar-foto` — busca visual por foto enviada
- `POST /api/chat` — conversa (cor, ocasião, preço, referência, prova)
- `POST /api/prova` — agenda uma prova
- `GET /api/painel` — provas e conversas (visão da loja)
