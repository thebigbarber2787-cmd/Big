# Teste de segurança autorizado em sistema de gestão de barbearia

**Autor:** Luan Barreto — suporte técnico e cibersegurança (em transição de carreira)
**Data:** 10 de dezembro de 2026
**Contexto:** teste autorizado, com o dono do negócio presente, em uma barbearia real que usa um sistema SaaS de gestão (agenda, comandas e financeiro). Nenhum dado de cliente é exposto neste documento: nomes, valores individuais e identificadores foram removidos ou generalizados.

## Objetivo

Responder, com evidência prática, a uma pergunta simples: **quanto poder um login comum de funcionário tem dentro do sistema que a empresa usa todos os dias?**

O teste foi conduzido com o assistente de IA que desenvolvo (Jarvis) executando as ações sob minha direção, com o proprietário acompanhando cada passo. Todas as alterações feitas durante o teste foram revertidas ou registradas ao final.

## Metodologia

1. Levantamento de leitura: o que o perfil comum consegue ver (relatórios, rankings, financeiro).
2. Testes de escrita controlados: agenda, cadastros e comandas, sempre com reversão planejada.
3. Teste de limite: tentar ultrapassar uma barreira que o sistema deveria impor (comanda fechada).
4. Monitoramento: simulação de ataque de força bruta SSH contra o servidor do laboratório, com detecção pelo SIEM Wazuh.
5. Registro completo: relatório em PDF e vídeo narrado das movimentações, entregues ao proprietário.

## Achados

### 1. Visibilidade excessiva
O perfil comum enxerga o ranking de desempenho e o faturamento de **todos** os profissionais da unidade (no mês do teste: ~1.000 serviços realizados e ~1.460 projetados). Se uma credencial comum vazar, o faturamento inteiro da empresa vaza junto.

### 2. Escrita em agendas alheias
Com o login comum foi possível bloquear horários e **mover um cliente da agenda de uma colega para outra agenda**, em poucos cliques.

### 3. Cadastro de cliente editável sem trilha
O nome do cliente de um atendimento **já finalizado e pago** foi alterado, e o histórico passou a exibir o novo nome. Na interface, não há registro visível de quem alterou, quando, nem qual era o valor anterior. Cadastro de cliente é documento da empresa: edição sem auditoria é risco operacional e de LGPD. (A alteração foi revertida ao final do teste.)

### 4. Comanda em nome de outro profissional
Foi possível criar um atendimento na agenda de outra profissional e **fechar a comanda** movimentando faturamento e comissão alheios. O sistema exibiu um aviso de possível divergência de comissão, mas permitiu concluir.

### 5. Ponto positivo: comanda fechada protegida
A tentativa de trocar o profissional de uma comanda já fechada, sem reabertura, foi **bloqueada**. Reabrir comanda fechada também foi negado ao perfil comum — só administrador consegue. Esse comportamento está correto e deve ser mantido.

### 6. Outros pontos observados
- Senha de cliente com mínimo de 4 caracteres e sem 2FA/captcha visível no acesso do cliente.
- Avaliações públicas expondo nomes, fotos e datas de clientes.
- Base de clientes exportável a partir do perfil comum.
- Sem histórico de sessões visível; troca de senha sem pedir a senha atual.

## Detecção com Wazuh (SIEM)

Para demonstrar o outro lado — a defesa — simulei um ataque de força bruta SSH (15 tentativas com senhas erradas contra o servidor do laboratório). O Wazuh detectou e registrou:

- **Regra 5712, nível 10** — "sshd: brute force trying to get access to the system"
- Horário, usuário tentado e IP de origem registrados como evidência
- Alertas de severidade média do período subiram de forma correspondente

É a diferença entre "alguém tentou entrar e ninguém viu" e "tentou, foi negado e ficou registrado".

## Recomendações entregues ao proprietário

1. **Permissões por função**: funcionário vê apenas a própria agenda e o próprio faturamento.
2. **Trilha de auditoria visível**: quem fez, o quê e quando — principalmente em cadastros, agendas e comandas.
3. **Travas em ações sensíveis**: confirmação reforçada para editar cadastro de cliente e fechar comanda em nome de terceiros.
4. **Login protegido**: 2FA, histórico de sessões, troca de senha exigindo a atual, encerramento remoto de sessões.
5. **Monitoramento contínuo**: SIEM (Wazuh) com alertas em tempo real e registro como prova.
6. **Rede**: fechar exposições desnecessárias à internet e usar acesso remoto apenas por rede privada (VPN/Tailscale).

## Entregáveis do projeto

- Relatório executivo em PDF (6 páginas) para o proprietário e, se ele decidir, para o fornecedor do sistema
- Vídeo narrado reconstituindo cada movimentação do teste
- Protótipo de sistema próprio com perfis (dono/funcionário/recepção), auditoria, 2FA e painel de segurança
- Protótipo de assistente virtual de atendimento com agendamento guiado e painel do dono
- Laboratório SOC com Wazuh operacional (ver `laboratorio-ciberseguranca-barbearia.md`)

## Lições aprendidas

- O maior risco de um SaaS para pequenos negócios raramente é "invasão externa": é **permissão ampla demais para o login do dia a dia**.
- Testar com o dono presente muda a conversa: ele vê o problema acontecer na própria tela, e a correção vira decisão de negócio, não opinião técnica.
- Reversão planejada e registro de tudo são o que separam um teste profissional de uma bagunça: cada ação do teste foi desfeita ou documentada.

---

*Documento de portfólio. Nomes de clientes e colegas, valores individuais, identificadores de comandas e endereços de rede foram removidos ou generalizados. O teste foi autorizado pelo proprietário do negócio e limitado ao ambiente dele.*
