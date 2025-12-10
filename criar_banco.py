import sqlite3

ARQUIVO_DB = "monitor.db"

def criar_banco():
    conn = sqlite3.connect(ARQUIVO_DB)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medidas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hostname TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            cpu_percent REAL NOT NULL,
            ram_percent REAL NOT NULL
        );
    """)

    conn.commit()
    conn.close()
    print("Banco e tabela 'medidas' criados (ou já existiam).")

if __name__ == "__main__":
    criar_banco()
