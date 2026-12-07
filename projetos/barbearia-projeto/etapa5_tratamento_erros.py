import tkinter as tk

clientes = []

app = tk.Tk()
app.title("Barbearia do luan - Cadastro")
app.geometry("360x640")

label = tk.Label(app, text="Cadastro de Cliente", font=("SegoenUI", 16))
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

label_lista = tk.Label(app, text="Clientes cadastrados:", font=("Segoe UI", 12))
label_lista.pack(pady=5)

lista_exibicao = tk.Label(app, text="", justify="left", fg="black")
lista_exibicao.pack(pady=5)

def mascarar_telefone(telefone):
    numeros = "".join(c for c in telefone if c.isdigit())
    if len(numeros) <= 4:
        return numeros
    return "*" * (len(numeros) - 4) + numeros[-4:]

def mascarar_telefone(telefone):
    numeros = "".join(c for c in telefone if c.isdigit())
    if len(numeros) <= 4:
        return numeros
    return "*" * (len(numeros) - 4) + numeros[-4:]

def cadastrar_clientes():
    try:
        nome = entrada_nome.get().strip()
        telefone = entrada_telefone.get().strip()

        if nome =="" or telefone =="":
            label_resultado.config(text="Preencha nome e telefone.", fg="red")
            return
        clientes.append((nome, telefone))
        label_resultado.config(text="Cliente cadastrado com sucesso!", fg="green")

        texto_lista = ""
        for c_nome, c_telefone in clientes:
            telefone_mascarado = mascarar_telefone(c_telefone)
            texto_lista += f"{c_nome} - {telefone_mascarado}\n"
        lista_exibicao.config(text=texto_lista)

    except Exception:
        label_resultado.config(text="Ocorrou um erro. tente novamente.", fg="red")

botao = tk.Button(app, text="Cadastrar", command=cadastrar_clientes)
botao.pack(pady=10)

app.mainloop()       
