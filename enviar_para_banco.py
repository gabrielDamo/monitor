import csv
import os
import requests

ARQUIVO_CSV = "medidas.csv"
ARQUIIVO_PROCESSADO = "medidas_processadas.csv"
URL_API = "https://SEUUSUARIO.pythonanywhere.com/api/upload"

def enviar_dados_para_api():
    if not os.path.exists(ARQUIVO_CSV):
        print(f"Arquivo {ARQUIVO_CSV} não existe.")
        return

    with open(ARQUIVO_CSV, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        linhas = list(reader)

    if len(linhas) <= 1:
        print("Nenhum dado para enviar.")
        return

    cabecalho = linhas[0]
    dados = linhas[1:]

    payload = []
    for hostname, timestamp, cpu, ram in dados:
        payload.append({
            "hostname": hostname,
            "timestamp": timestamp,
            "cpu": float(cpu),
            "ram": float(ram),
        })

    resp = requests.post(URL_API, json=payload)
    if resp.status_code != 200:
        print("Erro ao enviar para API:", resp.text)
        return

    # copia para medidas_processadas.csv
    with open(ARQUIVO_PROCESSADO, mode="a", newline="", encoding="utf-8") as f_out:
        writer = csv.writer(f_out)
        if os.path.getsize(ARQUIVO_PROCESSADO) == 0:
            writer.writerow(cabecalho)
        writer.writerows(dados)

    # limpa o CSV original
    with open(ARQUIVO_CSV, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(cabecalho)

    print(f"{len(dados)} registros enviados para a API e CSV limpo.")

if __name__ == "__main__":
    enviar_dados_para_api()
