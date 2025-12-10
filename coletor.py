import psutil
import time
import os
import csv
from datetime import datetime
import socket

ARQUIVO_CSV = "medidas.csv"
INTERVALO_SEGUNDOS = 10

def inicializar_arquivo_csv():
    if not os.path.exists(ARQUIVO_CSV):
        with open(ARQUIVO_CSV, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["hostname", "timestamp", "cpu_percent", "ram_percent"])

def coletar_medidas():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    hostname = socket.gethostname()
    timestamp = datetime.now().isoformat(timespec="seconds")
    return hostname, timestamp, cpu, ram

def salvar_medida_no_csv(hostname, timestamp, cpu, ram):
    with open(ARQUIVO_CSV, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([hostname, timestamp, cpu, ram])

def main():
    inicializar_arquivo_csv()
    print("Iniciando coleta de recursos... (Ctrl+C para parar)")
    while True:
        hostname, timestamp, cpu, ram = coletar_medidas()
        salvar_medida_no_csv(hostname, timestamp, cpu, ram)
        print(f"[{timestamp}] Host={hostname} | CPU={cpu}% | RAM={ram}%")
        time.sleep(INTERVALO_SEGUNDOS)

if __name__ == "__main__":
    main()
