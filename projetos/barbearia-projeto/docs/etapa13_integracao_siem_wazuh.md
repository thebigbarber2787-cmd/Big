Projeto:Barbearia do Luan (flask) --Laboratório de Segurança OWASP Top 10

Autor:Luan

Período: Agosto 2026

1. Objetivo da Etapa
Padronizar todo evento de segurança da aplicação
(login,logout,tentativa de 

acesso não autorizado, payloads suspeitos, bloqueio de conta) através de uma

função central registrar_evento_segurança(),e
validar a ingestão desses

eventos em um SIEM real (Wazuh),confirmando a cadeia completa

Flask (app_web.py)
    -> registrar_evento_seguranca()
    -> wazuh/acessos.log
    -> Wazuh Agent (Windows)
    -> Wazuh Manager (VM linux, Virtualbox)
    -> Wazuh Dashboard

2. Implantação

* Função central de log em wazuh/,chamada em todos os pontos sensiveis do

app_web.py(login sucesso/falho,bloqueio de conta,
   logout,acesso não

autorizado,payload suspeito).

* Evento padronizados no formato:

BARBEARIA - <timestamp> - IP: <ip> - Evento
    <TIPO> - <detalhe>

* Regra customizada criada em wazuh/
local_rules.xml,permitindo que o 

Wazuh reconheça e classifique os eventos da 
   aplicação com uma 

rule.id própria (100100),em vez de tratá-los como
   log genérico.

3. problemas de Infraetrutura encontrados e resolvidos

Esta etapa exigiu bem mais que troubleshooting de 
infraestrutura do que as 

anteriores.Registro aqui porque o processo de diagnóstico é,em si,parte

do aprendizado de um SOC/Blue Team.

3.1 Caminho de log incorreto no agente wazuh
Sintoma:eventos de login apareciam no terminal do
Flask, mas nunca

chegavam ao dashboard do Wazuh.

Causa raiz:existiam dosi arquivos acessos.log no 
projeto -- um na raiz

(desatualizado,de testes antigos)e outro de
wazuh/(o real,

sempre atualizado).O <localfile>no ossec.conf do 
agente apontava para 

o caminho errado(raiz do projeto,com pasta
incompleta).

Correção: ajuste do<location>No ossec.conf para
...\barbearia_projeto\wazuh\acessos.log,seguido
de Restart_Service -Name WazuhSvc

3.2 IP dinâmico da VM (modo Bridge)

Sintoma: o Wazuh Manager mudava de IP a acada boot/
reconexão de rede,

quebrando a comunicação com agente Windows.

causa raiz:adaptador de rede da VM configurado em modo Bridge,

herdando IP da rede fisica do notebook--que muda
conforme a rede WI-fi

Correção:migração para adaptador Host-Only
(virtualbox Host-onlyn Ethernet Adapter),fixando a
VM na faixa 192.168.56.x,indepedente da 

rede fisica do host.

3.3 Falha na memória (wazuh-manager em timeout)

Sintoma:Wazuh-manager.service falhava com Result:
timeout, e O

dashboard exibia [API connection] no API available 
to connect.

Causa rai:notebook com apenas 4GB de RAM DDR4
total.Com O

wazuh-manager subir todos os subprocessos a 
tempo.

Correção:redução do heap da JVM do indexer em

/etc/wazuh-indexer/jvm.options(-Xms1394m/-Xmx1394m->-Xms512m/-Xmx512m),

liberando memória suficiente para os três serviços
(indexer,manager,

dashboard) rodarem simultaneamente.

4. Evidência de validação

Evento de login capturado com regra customizada,
confirmando a cadeia

completa de ingestão

campo                Valor

Timestamp            Aug 23,2026 @ 13:18:52
Agente               DESKTOP-BAL4CLN
Rule description     Barbearia web app: acesso registrado ($metodo_http$url de $srcip)
Rule level           3
Rule ID              100100

5. LIções técnicas

* Log gerado com sucesso pela aplicaçao não
 significa que o SIEM está

 recebendo--é preciso validar o caminho real do
     <localfile>no agente.

*Redes Bridge são inadequadas para ambiente de 
laboratório que mudam de 

local:Host-Only garante estabilidade de IP.

*Em ambientes com RAM limitada, o heap da JVM
do OpenSearch/Wazuh indexer é

o primeiro ponto a ajustar antes de aumentar
  recursos da VM

*Diagnóstico sistemático(systemctl status,
journalctl,free -h,

ip a)permite isolar se o problema é de rede,
   memória ou configurção de 

   aplicação--evitando"tentativas e erro" às cegas.  
