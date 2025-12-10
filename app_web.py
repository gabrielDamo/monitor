from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime

# --- imports do monitoramento ---
import threading
import time
import json
import os
import psutil

ARQUIVO_DB = "monitor.db"
ARQUIVO_TEMP = "coletas_temp.json"
monitorando = False

app = Flask(__name__, static_folder="static", template_folder="static")


# ---------------------------------------------------
# Função utilitária para consultar o banco
# ---------------------------------------------------
def query_db(query, params=()):
    conn = sqlite3.connect(ARQUIVO_DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------
# ROTA: página inicial
# ---------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


# ---------------------------------------------------
# ROTA: lista de hosts distintos
# ---------------------------------------------------
@app.route("/api/hosts")
def api_hosts():
    rows = query_db("SELECT DISTINCT hostname FROM medidas ORDER BY hostname")
    return jsonify([r["hostname"] for r in rows])


# ---------------------------------------------------
# ROTA: busca de medidas para os gráficos
# ---------------------------------------------------
@app.route("/api/medidas")
def api_medidas():
    inicio = request.args.get("inicio")
    fim = request.args.get("fim")
    hostname = request.args.get("hostname")

    if not inicio or not fim:
        return jsonify({"error": "Parametros inicio e fim sao obrigatorios"}), 400

    try:
        dt_inicio = datetime.fromisoformat(inicio)
        dt_fim = datetime.fromisoformat(fim)
    except ValueError:
        return jsonify({"error": "Formato de data inválido"}), 400

    # Formato do timestamp igual ao gravado no banco
    inicio_str = dt_inicio.strftime("%Y-%m-%d %H:%M:%S")
    fim_str = dt_fim.strftime("%Y-%m-%d %H:%M:%S")

    params = [inicio_str, fim_str]
    where = "WHERE timestamp BETWEEN ? AND ?"

    if hostname and hostname != "todos":
        where += " AND hostname = ?"
        params.append(hostname)

    rows = query_db(
        f"""
        SELECT hostname, timestamp, cpu_percent, ram_percent
        FROM medidas
        {where}
        ORDER BY timestamp
        """,
        params,
    )

    return jsonify(rows)


# ===================================================
#            MONITORAMENTO CONTROLADO PELA WEB
# ===================================================

def thread_monitoramento():
    """Thread que coleta CPU/RAM a cada 60s,
    salva em arquivo local e no banco SQLite.
    """
    global monitorando

    while monitorando:
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        registro = {
            "hostname": "Servidor-Web",
            "timestamp": timestamp,
            "cpu": cpu,
            "ram": ram,
        }

        # 1) armazenamento local em arquivo JSON
        if not os.path.exists(ARQUIVO_TEMP):
            with open(ARQUIVO_TEMP, "w") as f:
                json.dump([], f)

        with open(ARQUIVO_TEMP, "r") as f:
            dados = json.load(f)

        dados.append(registro)

        with open(ARQUIVO_TEMP, "w") as f:
            json.dump(dados, f, indent=4)

        # 2) gravação imediata no banco para os gráficos
        conn = sqlite3.connect(ARQUIVO_DB)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO medidas (hostname, timestamp, cpu_percent, ram_percent) VALUES (?, ?, ?, ?)",
            ("Servidor-Web", timestamp, float(cpu), float(ram)),
        )
        conn.commit()
        conn.close()

        # coleta a cada 1 minuto
        time.sleep(60)


# ROTA: iniciar monitoramento
@app.route("/api/start_monitor", methods=["POST"])
def start_monitor():
    global monitorando

    if monitorando:
        return {"status": "already_running"}

    monitorando = True
    t = threading.Thread(target=thread_monitoramento)
    t.daemon = True
    t.start()
    return {"status": "started"}


# ROTA: parar monitoramento
@app.route("/api/stop_monitor", methods=["POST"])
def stop_monitor():
    global monitorando
    monitorando = False

    # opcional: limpa o arquivo local para próxima sessão
    if os.path.exists(ARQUIVO_TEMP):
        with open(ARQUIVO_TEMP, "w") as f:
            f.write("[]")

    return {"status": "stopped"}


# ROTA: status atual (para mostrar na tela)
@app.route("/api/get_status")
def get_status():
    return {"monitorando": monitorando}


# ===================================================

if __name__ == "__main__":
    app.run(debug=True)
