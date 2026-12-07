import tkinter as tk
import sqlite3
from cryptography.fernet import Fernet

with open("chave_secreta.key", "rb") as arquivo_chave:
    chave = arquivo_chave.read()

fernet = Fernet(chave)    

conexao = sqlite3.connect("clientes.db")
cursor = conexao.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL, telefone TEXT NOT NULL)")
conexao.commit()

app= tk.Tk()
app.title("Barbearia do luan - Cadastro")
app.geometry("360x640")

label = tk.Label(app, text="Cadastro do Cliente", font=("segoe UI", 16))
label.pack(pady=20)

label_nome = tk.Label(app, text="Nome:")
label_nome.pack(pady=(10, 0))
entrada_nome = tk.Entry(app, width=30)
entrada_nome.pack(pady=5)

label_telefone = tk.Label(app, text="Telefone:")
label_telefone.pack(pady=(10, 0))
entrada_telefone = tk.Entry(app, width=30)
entrada_telefone.pack(pady=5)

label_resultado = tk.Label(app, text="", fg="green")
label_resultado.pack(pady=10)

label_resultado = tk.Label(app, text="Clientes cadastrados:", font=("Segoe UI",12))
label_resultado.pack(pady=5)

lista_exibicao = tk.Label(app, text="", justify="left", fg="black")
lista_exibicao.pack(pady=5)

def mascarar_telefone(telefone):
    numeros = "".join(c for c in telefone if c.isdigit())
    if len(numeros) <= 4:
        return numeros
    return "*" * (len(numeros) - 4) + numeros[-4]

def cadastrar_clientes():
    try:
        nome = entrada_nome.get().strip()
        telefone = entrada_telefone.get().strip()
        telefone_criptografado = fernet.encrypt(telefone.encode()).decode()

        if nome == "" or telefone =="":
           label_resultado.config(text="Preencha nome e telefone.", fg="red")

        cursor.execute("INSERT INTO clientes (nome, telefone) VALUES (?, ?)", (nome, telefone_criptografado))
        conexao.commit()

        label_resultado.config(text="Cliente cadastrado com sucesso!", fg="green")

        cursor.execute("SELECT nome, telefone FROM clientes")
        todos = cursor.fetchall()

        texto_lista = ""
        for c_nome, c_telefone in todos:
            telefone_real = fernet.decrypt(c_telefone.encode()).decode()
            telefone_mascarado = mascarar_telefone(telefone_real)
            texto_lista += f"{c_nome} - {telefone_mascarado}\n"

    except Exception as erro:
            print("ERRO REAL:", erro)
            label_resultado.config(text="Ocorreu um erro. Tente novamente.", fg="red")    

botao = tk.Button(app, text="Cadastrar", command=cadastrar_clientes)
botao.pack(pady=10)

app.mainloop()

            
        
                           
       
    
