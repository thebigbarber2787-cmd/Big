# Assistentes virtuais com avatar: Cah e Daniel

Dois assistentes virtuais construídos em dezembro de 2026 para pequenos negócios locais: a **Cah**, para uma loja de trajes de festa, e o **Daniel**, para uma barbearia. Os dois têm avatar próprio que acena, voz e conversa — o cliente é atendido por um "rosto", não por um formulário.

## Cah — Carina Mendes Trajes (Criciúma/SC)

Assistente virtual dentro do site da loja, inspirada no conceito de assistente de marca (estilo Magalu):

- **Busca visual por foto**: a cliente manda um print do Instagram e a Cah encontra a peça no acervo. Motor CLIP (open-clip) com embeddings em SQLite, backend FastAPI.
- **Teste real**: print de um vestido azul de debutante → **Ref 2028 em 1º lugar** (similaridade 68), rodando no notebook, sem nuvem.
- **Conversa de vendedora**: pergunta cor, ocasião e referência; lembra da última peça vista; agenda prova e passa para o WhatsApp da loja.
- **Avatar**: ilustrado, acenando em vídeo em loop no botão do chat, com saudação em balão de fala.
- **Painel da vendedora**: provas agendadas, conversas e peças mais procuradas.

Arquitetura em camadas: busca visual (motor) → Cah (canal da cliente) → painel (ferramenta da loja). Catálogo sincronizado do WooCommerce do site existente, sem reconstruir o site.

## Daniel — Don Pettine Barbearia Club

Assistente virtual da barbearia, criado depois de um teste de segurança autorizado no sistema de gestão da casa:

- **Atendimento**: agenda corte e barba guiando o cliente, informa preços e combos sem inventar valores, aplica cupom de parceria na conversa.
- **Reativação**: identifica cliente sumido e oferece horário real com combo.
- **Painel do dono**: ocupação por barbeiro e registro de tentativas de acesso negadas, em tempo real.
- **Avatar em vídeo**: apresenta a barbearia ("Olá, sou Daniel Delfino, bem-vindo a Don Pettine, vamos marcar um horário?") e narra o passo a passo do teste de segurança para treinamento de donos de barbearia.

## Como os avatares foram criados

1. **Imagem**: geração de avatar ilustrado com balão de fala e plaquinha de nome; ajustes iterativos (nome, idade, cabelo grisalho, estilo levemente anime).
2. **Aceno**: animação da imagem em vídeo curto em loop; no site, o botão do chat usa `<video autoplay muted loop playsinline>` com a imagem como poster.
3. **Voz**: síntese de voz pt-BR; ajuste de tom com `rubberband=pitch` (atenção: conferir a taxa de amostragem do áudio antes de qualquer `asetrate` — 24 kHz ≠ 44,1 kHz já me custou uma frase acelerada).
4. **Sincronia**: vídeo gerado com movimento de fala, corte do início e atraso de áudio em milissegundos até a boca abrir no "Olá".
5. **Vídeos de apresentação**: cenas renderizadas com PIL + narração por cena + FFmpeg (concat), legendas com `drawtext`.

## Lições

- Avatar com rosto e voz aumenta a confiança do cliente em negócio local.
- Busca visual resolve o que busca por texto não resolve: a cliente tem o print, não o nome da peça.
- Segurança entra no desenho desde o início: permissões por papel no servidor, auditoria que nem o dono apaga, monitoramento com Wazuh.
- Construir em público, com teste real e número honesto (68 de similaridade, margem fina para o 2º colocado), vale mais que promessa.

## Stack

Python · FastAPI · CLIP (open-clip-torch) · SQLite · JavaScript (widget) · FFmpeg · TTS pt-BR · Tailscale + SSH (modo Jarvis) · Wazuh

---

*Luan Fernando Fernandes Barreto — barbeiro em transição para suporte técnico e cibersegurança. Projetos construídos com IA assistente (Muse/Jarvis), testes e decisões finais sempre meus.*
