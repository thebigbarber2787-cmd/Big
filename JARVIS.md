# Modo Jarvis — Muse + Luan no VS Code

Este repositório é a ponte entre o Muse e o VS Code do Luan.
O Muse escreve, testa e publica código aqui; o Luan baixa com um comando
e roda no notebook. Quando algo trava, o Luan manda a foto/texto do erro
para o Muse, que corrige e publica de novo.

## Como funciona (o ciclo)

1. **Muse publica** código novo ou correções neste repositório.
2. **Luan baixa**: no terminal do VS Code, dentro da pasta do projeto:
   `git pull`
3. **Luan roda** o projeto e testa.
4. **Travou?** Luan manda foto do erro ou cola o texto do terminal no chat.
5. **Muse corrige**, testa aqui e publica. Volta ao passo 2.

## Configuração única no notebook (5 minutos)

1. Instale o Git: https://git-scm.com/download/win (instalação padrão).
2. No VS Code: **Terminal → Novo Terminal** e rode:

```powershell
cd $HOME\Documents
git clone https://github.com/thebigbarber2787-cmd/Big.git projetos-luan
cd projetos-luan
code .
```

3. O VS Code pode pedir login no GitHub uma vez — autorize com a conta
   `thebigbarber2787-cmd`.

Pronto. A partir daí, cada projeto fica em `projetos/<nome>` e o ciclo é
só `git pull` → rodar → testar.

## Projetos

| Pasta | Projeto | Como rodar |
|---|---|---|
| `projetos/ca-assistente` | Ca — assistente virtual da Carina Mendes Trajes | ver `README.md` da pasta |
| `projetos/barbearia-projeto` | App da barbearia (Flask) + etapas de segurança OWASP + simulação de ataque + Wazuh | ver `README.md` da pasta |
| `projetos/laboratorio-ciberseguranca-barbearia.md` | Documentação do laboratório Wazuh/SOC | leitura |
| `projetos/wazuh-soc-lab.md` / `deteccao-resposta-soc.md` | Lab SOC e detecção/resposta | leitura |
| `projetos/javis.md` | Assistente Javis (projeto anterior do Luan) | leitura |

## Regras da parceria

- Código publicado aqui já foi testado pelo Muse antes do push.
- Fotos e arquivos binários grandes não vão pelo Git: ficam no pacote
  zip de cada projeto (ex.: pasta `fotos/` da Ca).
- Segredos (senhas, tokens) nunca entram no repositório.
- O Luan decide o que entra em produção; o Muse prepara e mostra.
