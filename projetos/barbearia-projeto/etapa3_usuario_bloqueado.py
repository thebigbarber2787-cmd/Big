import tkinter as tk

USUARIOS = {
    "luan": "1234",
    "cliente": "senha123"
}

MAX_TENTATIVAS = 3
tentativas_erradas = 0
bloqueado = False

app = tk.Tk()
app.title("Barbearia do Luan - Login")
app.geometry("360x640")

label = tk.Label(app, text="Login", font=("Segoe UI", 16))
label.pack(pady=20)

label_usuario = tk.Label(app, text="Usuario:")
label_usuario.pack(pady=(10, 0))
entrada_usuario = tk.Entry(app, width=30)
entrada_usuario.pack(pady=5)

label_senha = tk.Label(app, text="Senha:")
label_senha.pack(pady=(10, 0))
entrada_senha = tk.Entry(app, width=30, show="*")
entrada_senha.pack(pady=5)

label_resultado = tk.Label(app, text="", fg="red")
label_resultado.pack(pady=10)

def fazer_login():
    global tentativas_erradas, bloqueado

    if bloqueado:
        label_resultado.config(text="Conta bloqueada. Tente novamente mais tarde.", fg="red")
        return
    
    usuario = entrada_usuario.get()
    senha = entrada_senha.get()

    login_valido = usuario in USUARIOS and USUARIOS[usuario] == senha

    if not login_valido:
        tentativas_erradas += 1
        restantes = MAX_TENTATIVAS - tentativas_erradas

        if tentativas_erradas >= MAX_TENTATIVAS:
            bloqueado = True
            label_resultado.config(text="Conta bloqueada apos muitas tentativas.", fg="red")
        else:
            label_resultado.config(text=f"Usuario ou senha incorretos. Tentativas restantes: {restantes}", fg="red")
        return
        
    tentativas_erradas = 0
    label_resultado.config(text="Login realizado com sucesso!", fg="green")

botao = tk.Button(app, text="Entrar", command=fazer_login)
botao.pack(pady=10)

app.mainloop()