from cryptography.fernet import Fernet

chave = Fernet.generate_key()

with open("chave_secreta.key", "wb") as arquivo:
    arquivo.write(chave)

print("Chave gerada e salva em chave_secreta.key")    