import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt

ARQUIVO_DB = "monitor.db"


def conectar_banco():
    return sqlite3.connect(ARQUIVO_DB)


def ema(valores, alpha=0.2):
    """Calcula a média móvel exponencial de uma lista de valores."""
    if not valores:
        return []

    ema_vals = [valores[0]]  # começa com o primeiro valor
    for v in valores[1:]:
        novo = alpha * v + (1 - alpha) * ema_vals[-1]
        ema_vals.append(novo)
    return ema_vals


def consultar_e_plotar():
    inicio_str = entrada_inicio.get().strip()
    fim_str = entrada_fim.get().strip()

    # se datas vazias -> consulta tudo
    where = ""
    params = []

    if inicio_str and fim_str:
        try:
            # Espera formato: 2025-11-27 15:00
            dt_inicio = datetime.strptime(inicio_str, "%Y-%m-%d %H:%M")
            dt_fim = datetime.strptime(fim_str, "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showerror(
                "Erro de data",
                "Formato inválido. Use: YYYY-MM-DD HH:MM\nEx: 2025-11-27 14:30",
            )
            return

        where = "WHERE timestamp BETWEEN ? AND ?"
        params = [
            dt_inicio.isoformat(timespec="seconds"),
            dt_fim.isoformat(timespec="seconds"),
        ]

    try:
        conn = conectar_banco()
        cursor = conn.cursor()
        cursor.execute(
            f"""
            SELECT timestamp, cpu_percent, ram_percent
            FROM medidas
            {where}
            ORDER BY timestamp
        """,
            params,
        )
        rows = cursor.fetchall()
        conn.close()
    except Exception as e:
        messagebox.showerror("Erro no banco", f"Erro ao consultar: {e}")
        return

    if not rows:
        messagebox.showinfo("Consulta", "Nenhum dado encontrado para o período informado.")
        return

    tempos = []
    cpu_vals = []
    ram_vals = []

    for ts, cpu, ram in rows:
        # converte string de timestamp ISO para datetime
        tempos.append(datetime.fromisoformat(ts))
        cpu_vals.append(float(cpu))
        ram_vals.append(float(ram))

    cpu_ema = ema(cpu_vals, alpha=0.2)
    ram_ema = ema(ram_vals, alpha=0.2)

    # === Plot CPU ===
    plt.figure()
    plt.plot(tempos, cpu_vals, label="CPU (%)")
    plt.plot(tempos, cpu_ema, label="CPU EMA (%)", linestyle="--")
    plt.xlabel("Tempo")
    plt.ylabel("Uso de CPU (%)")
    plt.title("Uso de CPU com EMA")
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()

    # === Plot RAM ===
    plt.figure()
    plt.plot(tempos, ram_vals, label="RAM (%)")
    plt.plot(tempos, ram_ema, label="RAM EMA (%)", linestyle="--")
    plt.xlabel("Tempo")
    plt.ylabel("Uso de RAM (%)")
    plt.title("Uso de Memória RAM com EMA")
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.show()


# === Interface gráfica da tela de consulta ===
root = tk.Tk()
root.title("Consulta e Gráficos - Monitor de Recursos")

frame = ttk.Frame(root, padding=10)
frame.pack(fill=tk.BOTH, expand=True)

label_info = ttk.Label(
    frame,
    text="Informe data e hora inicial e final (ou deixe em branco para consultar tudo).\nFormato: YYYY-MM-DD HH:MM",
)
label_info.grid(row=0, column=0, columnspan=2, pady=5)

ttk.Label(frame, text="Data/hora início:").grid(row=1, column=0, sticky=tk.W, pady=5)
entrada_inicio = ttk.Entry(frame, width=25)
entrada_inicio.grid(row=1, column=1, pady=5)

ttk.Label(frame, text="Data/hora fim:").grid(row=2, column=0, sticky=tk.W, pady=5)
entrada_fim = ttk.Entry(frame, width=25)
entrada_fim.grid(row=2, column=1, pady=5)

btn_consultar = ttk.Button(frame, text="Consultar e Plotar Gráficos", command=consultar_e_plotar)
btn_consultar.grid(row=3, column=0, columnspan=2, pady=15)

root.mainloop()
