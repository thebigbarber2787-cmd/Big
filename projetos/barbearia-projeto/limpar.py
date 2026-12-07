import sqlite3

conn = sqlite3.connect("clientes.db")
cursor = conn.cursor()
cursor.execute("DELETE FROM clientes WHERE id = 140")
conn.commit()
print(f"Registros removidos: {cursor.rowcount}")

cursor.execute("SELECT id, nome, telefone FROM  clientes ORDER BY id DESC LIMIT 5")
print(cursor.fetchall())

conn.close()
