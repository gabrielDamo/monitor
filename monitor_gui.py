import tkinter as tk
from tkinter import messagebox
import psutil
import csv
import os
from datetime import datetime
import socket

ARQUIVO_CSV = "medidas.csv"
INTERVALO_SEGUNDOS = 10  # <= 60 para atender o requisito do professor

monitorando = False  # flag global de controle


def inicializar_arquivo_csv():
    """Garante que o CSV exista com cabeçalho."""
    if not os.path.exists(ARQUIVO_CSV):
        with open(ARQUIVO_CSV, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["hostname", "timestamp", "cpu_percent", "ram_percent"])


def coletar_medida():
    """Coleta CPU e RAM."""
    hostname = socket.gethostname()
    timestamp = datetime.now().isoformat(timespec="seconds")
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    return hostname, timestamp, cpu, ram


def salvar_medida_no_csv(hostname, timestamp, cpu, ram):
    with open(ARQUIVO_CSV, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([hostname, timestamp, cpu, ram])


def loop_coleta():
    """Loop chamado periodicamente pelo Tkinter."""
    global monitorando
    if not monitorando:
        return

    hostname, timestamp, cpu, ram = coletar_medida()
    salvar_medida_no_csv(hostname, timestamp, cpu, ram)

    # atualiza a tela
    label_status["text"] = f"Última coleta: {timestamp}"
    label_cpu["text"] = f"CPU: {cpu:.1f}%"
    label_ram["text"] = f"Memória RAM: {ram:.1f}%"

    # agenda próxima coleta
    root.after(INTERVALO_SEGUNDOS * 1000, loop_coleta)


def iniciar_monitoramento():
    global monitorando
    if monitorando:
        messagebox.showinfo("Monitor", "O monitor já está em execução.")
        return

    inicializar_arquivo_csv()
    monitorando = True
    label_status["text"] = "Monitoramento iniciado..."
    loop_coleta()


def parar_monitoramento():
    global monitorando
    if not monitorando:
        messagebox.showinfo("Monitor", "O monitor já está parado.")
        return

    monitorando = False
    label_status["text"] = "Monitoramento parado."


# === Interface gráfica (Tela inicial) ===
root = tk.Tk()
root.title("Monitor de Recursos - Trabalho de SO")

root.geometry("400x200")

titulo = tk.Label(root, text="Monitor de CPU e Memória RAM", font=("Segoe UI", 14, "bold"))
titulo.pack(pady=10)

label_status = tk.Label(root, text="Monitoramento ainda não iniciado.", font=("Segoe UI", 10))
label_status.pack(pady=5)

label_cpu = tk.Label(root, text="CPU: ---%", font=("Segoe UI", 11))
label_cpu.pack()

label_ram = tk.Label(root, text="Memória RAM: ---%", font=("Segoe UI", 11))
label_ram.pack()

frame_botoes = tk.Frame(root)
frame_botoes.pack(pady=15)

btn_iniciar = tk.Button(frame_botoes, text="Iniciar Monitoramento", command=iniciar_monitoramento)
btn_iniciar.pack(side=tk.LEFT, padx=10)

btn_parar = tk.Button(frame_botoes, text="Parar Monitoramento", command=parar_monitoramento)
btn_parar.pack(side=tk.LEFT, padx=10)

label_intervalo = tk.Label(
    root,
    text=f"Coletando a cada {INTERVALO_SEGUNDOS} segundos (<= 60s como exigido).",
    font=("Segoe UI", 8)
)
label_intervalo.pack(side=tk.BOTTOM, pady=5)

if __name__ == "__main__":
    root.mainloop()
