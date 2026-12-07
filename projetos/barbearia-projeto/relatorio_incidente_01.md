# Relatorio de incidente #01

**Data do incidente:** 31/07/2026
**Data do relatorio:** 01/08/2026
**Responsavel:** Luan Barreto

## Resumo

IP 127.0.0.1 tentou um ataque de força bruta fazendo 12 requisições quando o máximo é 5. O alvo foi o cadastro dos clientes, através do analisador de log o Python gerou os alertas. Hoje nosso sistema consegue detectar os ataques.

## Detalhes técnicos

-**IP de origem:**127.0.0.1
-**Rota alvo:** '/' (cadastro de clientes)
-**Total de requisições:** 12
-**Limite configurado:** 5
-**Ferramenta de detecção:** 'analisador_log.py'
-**Arquivo de saida:** 'alertas.txt'
-**Duração do ataque:** 3:03:57 (entre 14:38:54 e 17:42:51)

## Status
-[x] Ataque detectado (pós-análise de log)
-[ ] Ataque bloqueado em tempo real
-[ ] Regras de Wazuh testadas em ambiente real

## Sessão 03-04/08/2026 - Validação de detecção e nova regra de XSS

###1. Correção de infraestrutura
- Identificado e corrigido: pasta compartilhada do Virtualbox ('sf_wazuh') apontava
  para um caminho ja excluido. O Linux remontou automaticamente como'sf_wazuh_1'
- Corrigido 'ossec.conf': '<location> do 'localfile' da barbearia atualizado de 
  '/media/sf_wazuh/acessos.log' para '/media/sf_wazuh_1/acessos.log'.
- Removida duplicação acidental de tag '<ossec_config>' no meio do 'ossec.conf',
  que invalidava a estrutura XML.

### 2. Validação das regras de brute-force (100100-100102)
- Gerado tráfego real via 'simular_ataque.py' (12 requisições POST em sequência).
- Confirmado disparo das regras:
  -**100101** (nivel 5): requsicão POST individual detectada.
  -**100102** (nivel 8): rajada de POSTs / possivel automação (MITRE T1110).
- Confirmado no dashboard Thret Hunting: 65 hits em 24h

### 3. Nova vulnerabilidade encontrada: XSS armazenado
- Analisado 'etapa6_sql_seguro.py' e 'app_web.py': ambos ja usam queries
  paramentrizadas ('?'), sem risco de SQL injection.
- Encontrado XSS armazenado real em 'app_web.py': nome do cliente inserido no
  HTML sem escape, na listagem de clientes cadastrados.

### 4. Mitigação e detecção implementadas
- Adicionada função 'contem_payload_suspeito()' em 'app_web.py', detectando
  padrões como '<script', 'onerror=', 'onload=', 'javascript:', '<img', '<svg'.
- Criada regra Wazuh **100104** (nivel 10) em 'local_rules.xml', disparando
  quando o log contém 'ALERTA: payload_suspeito'.
- Testado com payloads reais: regra disparou corretamente.

### Observação
- **Atualização 04/08/2026:** XSS corrigido de fato. Adicionado 'from markupsafe
  import escape' em 'app_web.py', aplicado em 'escape(c_nome)' na renderização
  da lista de clientes. Testado com múltiplos payloads ('<script>alert(1)</script>
  até 'alert(3)') - todos exibidos como textopuro, sem execução.
- Também corrigido bug secundário encontradodurante o teste: a variável
  '{lista_html}' tinha sido substituída por texto literal na linha do '<ul>',
  fazendo a lista de clientes não aparecer. Corrigido para '<ul>{lista_html}</ul>'.

  ### Proximos passos
  - Investigar por que o agente Windows (DESKTOP-BAL4CLN) aparece como
    "Disconnected" no dashboard.

  ## Sessão 04/08/2026 (parte 2) — Agente Windows desconectado

### Diagnóstico
- sudo /var/ossec/bin/agent_control -l mostrava o agente DESKTOP-BAL4CLN
  como IP: any, Disconnected.
- Serviço "Wazuh" no Windows (services.msc) estava *em execução* — o
  problema não era o serviço parado.
- Causa raiz: o IP da VM Wazuh havia mudado novamente (para 192.168.7.45),
  mas o agente ainda apontava para o IP antigo (192.168.7.51) em:
  C:\Program Files (x86)\ossec-agent\ossec.conf

### Correção
- Editado <address> em ossec.conf (aberto como administrador) para o
  IP atual da VM.
- Reiniciado o serviço "Wazuh" via services.msc.
- Confirmado reconexão: agent_control -l passou a mostrar Active.

### Observação importante para o futuro
- O IP da VM Wazuh muda com frequência entre sessões (já mudou pelo menos
  3 vezes: .176, .177, .51, .45). Sempre que o agente aparecer
  como "Disconnected", **checar primeiro se o IP em ossec.conf bate com
  o IP atual da VM** (via ip a na VM) antes de investigar outras causas.
- Mesmo problema já afetou a pasta compartilhada do VirtualBox
  (sf_wazuh → sf_wazuh_1) em sessão anterior — ambos os problemas têm
  a mesma causa raiz: a rede/IP da VM não é estável entre boots.