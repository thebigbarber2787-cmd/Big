# Modo Jarvis — assistente de IA com acesso seguro ao meu notebook

> Construído em 9–10 de dezembro de 2026. Referência: o J.A.R.V.I.S. do Homem de Ferro —
> um assistente que fala, entende o contexto e executa. Este documento registra a
> arquitetura, o passo a passo e as decisões de segurança.

## O que é

O **Modo Jarvis** é a minha ponte de trabalho com o **Muse** (assistente de IA da Meta):
ele mora numa aba do meu VS Code, conversa comigo por voz, publica código neste
repositório e — com a minha autorização — acessa meu notebook por uma rede privada
criptografada para executar tarefas de verdade: rodar projetos, corrigir erros,
organizar arquivos e monitorar meu laboratório de cibersegurança.

## Arquitetura (4 pontes)

| Ponte | Função |
|---|---|
| **Muse no VS Code** (muse.ai na aba do navegador integrado) | Cérebro e voz: mesma memória e conversa do celular, do lado do código |
| **GitHub** (este repositório) | Mãos no código: o Muse escreve, testa e publica; eu baixo com `git pull` e rodo |
| **Tailscale** (rede privada WireGuard) | Estrada segura: rede privada só entre meus aparelhos e o Muse — nada exposto à internet |
| **SSH só por chave** | Mãos no notebook: terminal remoto sem senha, escutando só na rede privada |

## Como foi montado (sessão de 9–10/12/2026)

1. **GitHub**: repositório `Big` com `JARVIS.md` (protocolo de trabalho) e os projetos
   publicados (Ca — assistente virtual, laboratório de cibersegurança).
2. **Notebook**: clone em `Documentos\projetos-luan`, VS Code com a pasta confiável,
   Muse logado na aba do navegador integrado (Ctrl+Shift+P → Browser: Open Integrated
   Browser → muse.ai).
3. **Voz**: comandos falados ("Jarvis, abre minha agenda") com resposta falada —
   agenda do dia, Spotify e status dos projetos por voz.
4. **Tailscale**: conta criada, notebook `desktop-bal4cln` conectado, aparelho `muse`
   aprovado por mim no painel. Rede privada ativa.
5. **SSH** (em andamento nesta sessão): OpenSSH Server no Windows, chave pública do
   Muse autorizada, `PasswordAuthentication no`, `ListenAddress` restrito ao IP da
   rede privada (100.x) — o SSH não responde fora do Tailscale.

## Decisões de segurança

- **Nada aberto para a internet**: nenhuma porta do roteador foi aberta. O acesso só
  existe dentro da rede privada criptografada (WireGuard).
- **Sem senha**: o SSH aceita somente a chave criptográfica do Muse. Força bruta não
  funciona contra chave.
- **Aprovação e revogação**: cada aparelho novo na rede precisa do meu clique para
  entrar; posso revogar o acesso em segundos removendo o aparelho no painel do
  Tailscale ou apagando a chave do notebook.
- **Ações com registro**: tudo o que o Muse faz passa pela nossa conversa, com
  aprovação nas ações sensíveis. Nada é apagado ou alterado sem meu pedido.
- **Segredos fora do repositório**: senhas e tokens nunca entram no GitHub; binários
  e fotos pesadas ficam fora do versionamento.

## O que o Jarvis já faz por mim

- Agenda do dia falada, com compromissos e janelas livres;
- Controle do Spotify por voz (play, pausa, próxima, volume);
- Código publicado e testado neste repositório (projeto Ca, laboratório Wazuh);
- Acompanhamento de candidaturas, estudos (DIO/UNINTER) e projetos da barbearia;
- Com o SSH ativo: subir servidores, corrigir erros e organizar arquivos direto no
  notebook — o "me manda a foto do erro" vira "Jarvis, resolve aí".

## Próximos passos

- [ ] Concluir o SSH e testar a primeira sessão remota;
- [ ] Subir a **Ca** (assistente virtual da Carina Mendes Trajes) direto pelo Jarvis;
- [ ] Acessar o painel do **Wazuh** do laboratório pela rede privada;
- [ ] Briefing de voz toda manhã (agenda + candidaturas + estudos);
- [ ] Extensão Muse para Chrome (navegação nas minhas sessões web).

---

*Projeto pessoal de Luan Fernando Fernandes Barreto — barbeiro em transição para
cibersegurança, construindo em público: suporte técnico, SOC e IA aplicada.*
