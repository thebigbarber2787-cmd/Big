import tkinter as tk

# "Banco de dados" de usuarios - senha em texto puro(vulneravel de proposito)
USUARIOS = {
    "luan": "1234",
    "cliente": "senha123"
}

app = tk.Tk()
app.title("Barbearia do Luan - Login")
app.geometry("360x640")

label = tk.Label(app, text="Login", font=("Segoe UI", 16))
label.pack(pady=20)

label_usuario = tk.Label(app, text="Usuario:")
label_usuario.pack(pady=(10, 0))
entrada_usuario = tk.Entry(app, width=30)
entrada_usuario.pack(pady=5)

label_senha = tk.Label(app, text="Senha")
label_senha.pack(pady=(10, 0))
entrada_senha = tk.Entry(app, width=30)
entrada_senha.pack(pady=5)

label_resultado = tk.Label(app, text="", fg="red")
label_resultado.pack(pady=10)

def fazer_login():
    usuario = entrada_usuario.get()
    senha = entrada_senha.get()
    
    if usuario not in USUARIOS:
        label_resultado.config(text="Erro: usuario nao encontrado.")
        return
   
    if USUARIOS[usuario] != senha:
        label_resultado.config(text="Erro: senha incorreta.")
        return
    
    label_resultado.config(text="Login realizado com sucesso!", fg="green")

botao = tk.Button(app, text="Entrar", command=fazer_login)
botao.pack(pady=10)

app.mainloop()




                                         