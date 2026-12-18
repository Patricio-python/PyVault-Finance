from sqlcipher3 import dbapi2 as sqlite

class DatabaseManager:
    def __init__(self, db_path="database/financas.db", senha=""):
        self.db_path = db_path
        self.senha = senha
        self._criar_tabelas()

    def conectar(self):
        conn = sqlite.connect(self.db_path)
        cursor = conn.cursor()
        # Escapa aspas simples na senha para evitar erro de sintaxe SQL
        senha_segura = self.senha.replace("'", "''")
        cursor.execute(f"PRAGMA key = '{senha_segura}';")
        # Testa se a chave destravou o banco corretamente
        cursor.execute("SELECT count(*) FROM sqlite_master;")
        return conn

    def _criar_tabelas(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL,          -- Formato YYYY-MM-DD
                tipo TEXT NOT NULL,          -- 'GANHO' ou 'GASTO'
                categoria TEXT NOT NULL,
                descricao TEXT,
                valor REAL NOT NULL
            )
        """)
        conn.commit()
        conn.close()
