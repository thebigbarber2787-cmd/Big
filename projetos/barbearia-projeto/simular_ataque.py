import requests
import time
url = "http://127.0.0.1:5000/"

for i in range(12):
    resposta = requests.post(url, data={"nome": "", "telefone": ""})
    print(f"Requisicao {i+1} enviada - status: {resposta.status_code}")
    time.sleep(2)