import re
from datetime import datetime

nome_arquivo_log = "acessos.log"
limite_requisicoes = 5

contagem_por_ip = {}
horarios_por_ip = {}

with open(nome_arquivo_log, "r", encoding="utf-8") as arquivo:
    linhas = arquivo.readlines()

for linha in linhas:
    resultado_ip = re.search(r"IP:\s*([\d\.]+)", linha)
    resultado_data = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", linha)

    if resultado_ip and resultado_data:
        ip = resultado_ip.group(1)
        data_texto = resultado_data.group(1)
        data_hora = datetime.strptime(data_texto, "%Y-%m-%d %H:%M:%S")

        if ip in contagem_por_ip:
            contagem_por_ip[ip] += 1
        else:    
            contagem_por_ip[ip] = 1

        if ip in horarios_por_ip:
            if data_hora < horarios_por_ip[ip]["primeiro"]:
                horarios_por_ip[ip]["primeiro"] = data_hora
            if data_hora > horarios_por_ip[ip]["ultimo"]:       
                horarios_por_ip[ip]["ultimo"] = data_hora
        else:
            horarios_por_ip[ip] = {"primeiro": data_hora, "ultimo": data_hora}

print("Contagem de requisiçoes por IP:")
for ip, total in contagem_por_ip.items():
    print(f"IP {ip} - {total} requisiçoes")   

print()
print("verificando IPs suspeitos:")

alertas = []

for ip, total in contagem_por_ip.items():
    if total > limite_requisicoes:
        primeiro_horario = horarios_por_ip[ip]["primeiro"]
        ultimo_horario = horarios_por_ip[ip]["ultimo"]
        duracao = ultimo_horario - primeiro_horario

        mensagem = (
            f"ALERTA: IP {ip} fez {total} requisicoes (limite: {limite_requisicoes}) "
            f"entre {primeiro_horario} e {ultimo_horario} (duracao: {duracao})"
        )
        print(mensagem)
        alertas.append(mensagem)

with open("alertas.txt", "w", encoding="utf-8") as arquivo_alertas:
    for alerta in alertas:
        arquivo_alertas.write(alerta + "\n")        

