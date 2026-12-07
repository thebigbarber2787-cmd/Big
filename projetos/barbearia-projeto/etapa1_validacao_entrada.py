import tkinter as tk

app = tk.Tk()
app.title("Barbearia do Luan")
app.geometry("360x640")

label = tk.Label(app, text="Bem vindo a Barbearia!", font=("Segoe UI", 16))
label.pack(pady=20)

label_nome = tk.Label(app, text= "Digite seu nome:")
label_nome.pack(pady=(10, 0))

entrada_nome = tk.Entry(app, width=30)
entrada_nome.pack(pady=5)

def salvar_nome():
    nome = entrada_nome.get()
    print("Nome recebido:", nome)

botao = tk.Button(app, text="Salvar", command=salvar_nome)
botao.pack(pady=10)

app.mainloop()
