# Laboratório de Cibersegurança — Segurança aplicada a uma barbearia real

> Projeto prático de cibersegurança e SOC: análise autorizada do sistema de gestão de uma barbearia, laboratório de monitoramento com Wazuh, simulação de ataque com detecção comprovada e construção de um sistema próprio com segurança desde a arquitetura.
>
> **Ética e escopo:** nenhuma invasão foi realizada. A análise usou acesso legítimo de usuário e páginas públicas, em modo somente leitura. Testes ativos foram executados apenas no laboratório próprio. Nenhum dado de cliente real é exposto neste documento.

**Período:** 08–09 de dezembro de 2026
**Stack:** Wazuh (SIEM/XDR), VirtualBox, Linux, Windows Agent, Python, análise de permissões e LGPD

---

## 1. Análise autorizada do sistema atual

Com o acesso legítimo de um profissional da casa e as páginas públicas do sistema de agendamento, foram documentados os seguintes achados:

| # | Achado | Impacto | Recomendação |
|---|--------|---------|--------------|
| 1 | **Permissões excessivas:** um perfil comum de barbeiro enxerga ranking, faturamento e comandas de todos os profissionais | Vazamento de uma senha expõe a operação inteira | Permissões mínimas por papel (barbeiro só vê a própria agenda e o próprio faturamento) |
| 2 | **Senhas fracas de clientes:** mínimo de 4 caracteres, sem captcha ou 2FA visível | Força bruta e credential stuffing viáveis | Senha forte (8+), 2FA, limitação de tentativas |
| 3 | **Avaliações públicas expõem dados:** nome completo, foto e data/hora dos clientes | Exposição de dados pessoais (LGPD) | Exibir apenas primeiro nome, sem foto/data exata |
| 4 | **Itens internos no catálogo público:** "Falta Justificada", "Intervalo", produtos "(Bancada)" | Vazamento de rotina interna | Separar catálogo público de itens internos |
| 5 | **Link "Termos de uso" retorna 404** | Falta de transparência contratual | Publicar termos e política de privacidade |
| 6 | **Base de clientes exportável em planilha** (1.512 clientes únicos em 90 dias) | Risco LGPD alto em caso de vazamento | Exportação restrita ao dono, com registro de auditoria |
| 7 | **Rede da loja:** IPv4 público dinâmico; exposição do roteador ainda não auditada | Superfície de ataque desconhecida | Auditoria de rede, portas fechadas, VPN, Wi-Fi separado |
| 8 | **WhatsApp sem confirmação de identidade** | Golpe de troca de número/identidade | Procedimento anti-golpe (confirmação por canal alternativo) |

**Lição principal:** o maior risco de um pequeno negócio raramente é um "hacker de filme" — é permissão excessiva + senha fraca + base de clientes sem proteção.

## 2. Laboratório SOC com Wazuh

Ambiente montado para monitorar e responder:

- **VM Wazuh** (VirtualBox, rede host-only): manager + indexer (OpenSearch) + dashboard
- **Agente Windows** no notebook de trabalho, gerando eventos reais (logon, serviços, proteção)
- Painel acessado pelo navegador do notebook

### Incidente real de troubleshooting — indexer não subia

Na primeira subida, o dashboard respondia *"Wazuh dashboard server is not ready yet"*. Diagnóstico:

```bash
ip a                                                        # localizar a VM na rede
sudo systemctl is-active wazuh-indexer wazuh-manager wazuh-dashboard
# → failed / active / active

sudo systemctl status wazuh-indexer --no-pager -l | head -40
# → Active: failed (Result: timeout)

free -h
# → Mem: 3.8Gi total, Swap: 0B
```

**Causa raiz:** o indexer (OpenSearch) estourou o tempo-limite de inicialização do systemd numa VM com 3,8 GB de RAM e sem swap.
**Correção:** `sudo systemctl restart wazuh-indexer` e aguardar a subida completa (~3 min). Em seguida o painel abriu normalmente.
**Melhoria registrada:** elevar a RAM da VM para 6 GB e adicionar swap.

Estado após a recuperação: **1 agente ativo na VM + agente Windows**, 79 alertas nas últimas 24h (5 medium, 74 low) — o laboratório coletando e classificando eventos de verdade.

## 3. Simulação de ataque — força bruta SSH detectada

Ataque controlado executado contra a própria VM do laboratório:

```bash
for i in $(seq 1 8); do ssh -o StrictHostKeyChecking=no -o BatchMode=yes hacker@localhost 2>/dev/null; done
```

Resultado no **Threat Hunting** em menos de um minuto:

- **Regra 5712 — nível 10:** *"sshd: brute force trying to get access to the system. Non-existent user"*
- **Regra 5710 — nível 5:** cada tentativa individual de login com usuário inexistente

O SIEM reconheceu o padrão de força bruta, elevou a severidade e registrou quem, quando e como — exatamente o comportamento esperado de um SOC: **detectar, classificar e dar contexto para responder**.

## 4. Arquitetura de proteção proposta (duas camadas)

1. **Rede fechada:** endereço fixo/DDNS, portas fechadas, acesso remoto só via VPN, Wi-Fi de clientes separado da rede administrativa.
2. **Monitoramento contínuo (Wazuh):** agentes nos equipamentos, alertas em tempo real, painel do dono e relatório mensal de eventos.

Hospedagem do manager: VPS (~R$ 40–60/mês) ou mini-PC local — nunca expor o Wazuh diretamente à internet; acesso remoto via VPN/Tailscale.

## 5. Sistema próprio construído com segurança

Como resposta definitiva aos achados, foi construído um sistema de gestão próprio (agenda, clientes, comandas/caixa, clube de assinatura, CRM, relatórios, catálogo e agendamento público) com a segurança que faltava:

- Login com **senha forte verificada no servidor** (hash com salt) + **2FA**
- **Papéis com permissões mínimas:** Dono (tudo), Barbeiro (só a própria agenda/faturamento), Recepção (operação sem relatórios financeiros completos)
- **Auditoria:** registro de quem acessou e alterou o quê
- **LGPD:** consentimento no cadastro, exportação da base só pelo dono (registrada), avaliações públicas só com primeiro nome
- **Painel de segurança:** status de monitoramento, alertas e simulação de ataque demonstrável
- Sessões com expiração e encerramento remoto

## 6. Lições aprendidas

- Permissão excessiva é a vulnerabilidade nº 1 de sistemas de pequeno negócio.
- SIEM só é útil com dimensionamento correto: RAM/swap insuficientes derrubam o indexer antes de qualquer ataque.
- Detectar é metade do trabalho: classificar severidade e registrar contexto é o que permite responder.
- Segurança vende melhor com demonstração: mostrar o alerta acontecendo vale mais que qualquer slide.
- Documentar tudo (comandos, erros, correções) transforma prática em portfólio.

## 7. Próximos passos

- [ ] Alertas do Wazuh no celular (Telegram)
- [ ] Acesso ao painel pelo celular via VPN/Tailscale
- [ ] Troca da senha padrão do admin e RAM da VM para 6 GB
- [ ] Demonstração controlada ao dono da barbearia e assinatura da autorização de teste
- [ ] Auditoria da rede da loja (roteador, Wi-Fi, portas)

---

*Parte da minha transição para cibersegurança/SOC — construindo em público, com laboratório real e documentação honesta.*
