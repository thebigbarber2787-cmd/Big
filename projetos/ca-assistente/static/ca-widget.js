/* Widget da Ca — assistente virtual Carina Mendes Trajes.
   Este é o código que entra no site (WordPress): basta incluir
   <link rel="stylesheet" href="ca-widget.css"> e <script src="ca-widget.js"></script>
   e definir window.CA_API com o endereço do servidor da Ca. */
(function () {
  const API = window.CA_API || "";
  let ultimaReferencia = null;

  const css = document.createElement("link");
  css.rel = "stylesheet"; css.href = API + "/static/ca-widget.css";
  document.head.appendChild(css);

  const raiz = document.createElement("div");
  raiz.id = "ca-raiz";
  raiz.innerHTML = `
    <button id="ca-botao" aria-label="Falar com a Ca">
      <span class="ca-avatar">Ca</span><span class="ca-online"></span>
    </button>
    <section id="ca-janela" hidden>
      <header>
        <span class="ca-avatar grande">Ca</span>
        <div><strong>Ca</strong><small>assistente da Carina Mendes Trajes · online</small></div>
        <button id="ca-fechar" aria-label="Fechar">×</button>
      </header>
      <div id="ca-mensagens"></div>
      <div id="ca-rapidos">
        <button data-acao="foto">📷 Procurar por foto</button>
        <button data-texto="quero vestido de 15 anos">15 anos</button>
        <button data-texto="tem vestido verde?">Vestido verde</button>
        <button data-texto="quero agendar uma prova">Agendar prova</button>
      </div>
      <form id="ca-form">
        <label class="ca-foto" title="Enviar foto">📷<input type="file" id="ca-arquivo" accept="image/*" hidden></label>
        <input id="ca-texto" placeholder="Escreva para a Ca..." autocomplete="off">
        <button type="submit">➤</button>
      </form>
    </section>`;
  document.body.appendChild(raiz);

  const janela = raiz.querySelector("#ca-janela");
  const mensagens = raiz.querySelector("#ca-mensagens");

  function bolha(texto, quem) {
    const div = document.createElement("div");
    div.className = "ca-msg " + quem;
    div.textContent = texto;
    mensagens.appendChild(div);
    mensagens.scrollTop = mensagens.scrollHeight;
    return div;
  }

  function digitando() {
    const div = bolha("digitando…", "ca digitando");
    return () => div.remove();
  }

  function cartoes(lista) {
    lista.forEach((c) => {
      const div = document.createElement("div");
      div.className = "ca-cartao";
      div.innerHTML = `
        ${c.foto ? `<img src="${API}${c.foto}" alt="">` : ""}
        <div>
          <strong>Ref ${c.referencia}</strong> ${c.similaridade ? `<span class="ca-sim">${c.similaridade}% parecida</span>` : ""}
          <p>${c.nome}</p>
          <p><b>${c.preco}</b> · Tamanhos: ${c.tamanhos}</p>
          <button>Quero provar</button>
        </div>`;
      div.querySelector("button").onclick = () => {
        ultimaReferencia = c.referencia;
        enviarTexto("quero provar");
      };
      mensagens.appendChild(div);
    });
    mensagens.scrollTop = mensagens.scrollHeight;
  }

  async function enviarTexto(texto) {
    bolha(texto, "cliente");
    const parar = digitando();
    try {
      const r = await fetch(API + "/api/chat", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ texto, ultima_referencia: ultimaReferencia }),
      });
      const dados = await r.json();
      parar();
      bolha(dados.resposta, "ca");
      if (dados.referencia) ultimaReferencia = dados.referencia;
      if (dados.cartoes && dados.cartoes.length) {
        cartoes(dados.cartoes);
        ultimaReferencia = dados.cartoes[0].referencia;
      }
    } catch (e) {
      parar();
      bolha("Ops, tive um probleminha aqui. Tenta de novo em instantes?", "ca");
    }
  }

  async function enviarFoto(arquivo) {
    bolha("📷 Foto enviada", "cliente");
    const parar = digitando();
    const form = new FormData();
    form.append("foto", arquivo);
    try {
      const r = await fetch(API + "/api/buscar-foto", { method: "POST", body: form });
      const dados = await r.json();
      parar();
      if (dados.resultados && dados.resultados.length) {
        bolha("Analisei sua foto! A peça mais parecida que temos é essa:", "ca");
        cartoes(dados.resultados);
        ultimaReferencia = dados.resultados[0].referencia;
        bolha("Quer que eu separe essa peça para você provar?", "ca");
      } else {
        bolha("Não achei uma peça parecida no acervo ainda. Me fala a cor ou a ocasião que eu te mostro opções!", "ca");
      }
    } catch (e) {
      parar();
      bolha("Não consegui analisar essa foto. Tenta outra?", "ca");
    }
  }

  raiz.querySelector("#ca-botao").onclick = () => {
    janela.hidden = !janela.hidden;
    if (!janela.hidden && !mensagens.children.length) {
      bolha("Oi! Sou a Ca, da Carina Mendes Trajes 💛 Me manda uma foto do vestido que você procura, ou me fala a cor, a ocasião ou a referência que eu te ajudo a achar!", "ca");
    }
  };
  raiz.querySelector("#ca-fechar").onclick = () => (janela.hidden = true);
  raiz.querySelector("#ca-form").onsubmit = (e) => {
    e.preventDefault();
    const campo = raiz.querySelector("#ca-texto");
    if (campo.value.trim()) { enviarTexto(campo.value.trim()); campo.value = ""; }
  };
  raiz.querySelector("#ca-arquivo").onchange = (e) => {
    if (e.target.files[0]) enviarFoto(e.target.files[0]);
  };
  raiz.querySelectorAll("#ca-rapidos button").forEach((b) => {
    b.onclick = () => {
      if (b.dataset.acao === "foto") raiz.querySelector("#ca-arquivo").click();
      else enviarTexto(b.dataset.texto);
    };
  });
})();
