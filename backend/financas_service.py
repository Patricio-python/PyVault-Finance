from datetime import date, timedelta

class FinancasService:
    def __init__(self, db_manager):
        self.db = db_manager

    def adicionar_transacao(self, data_iso, tipo, categoria, descricao, valor):
        conn = self.db.conectar()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO transacoes (data, tipo, categoria, descricao, valor)
            VALUES (?, ?, ?, ?, ?)
        """, (data_iso, tipo, categoria, descricao, valor))
        conn.commit()
        conn.close()

    def obter_dados_ultimos_30_dias(self):
        hoje = date.today()
        inicio = hoje - timedelta(days=29)
        data_inicio_str = inicio.strftime("%Y-%m-%d")
        data_fim_str = hoje.strftime("%Y-%m-%d")

        conn = self.db.conectar()
        cursor = conn.cursor()

        # Totais para KPIs e Gráfico 1
        cursor.execute("""
            SELECT tipo, SUM(valor) FROM transacoes
            WHERE data BETWEEN ? AND ?
            GROUP BY tipo
        """, (data_inicio_str, data_fim_str))
        totais = dict(cursor.fetchall())

        # Evolução diária para Gráfico 2
        cursor.execute("""
            SELECT data, tipo, SUM(valor) FROM transacoes
            WHERE data BETWEEN ? AND ?
            GROUP BY data, tipo
            ORDER BY data
        """, (data_inicio_str, data_fim_str))
        serie_diaria = cursor.fetchall()
        conn.close()

        ganhos = totais.get("GANHO", 0.0)
        gastos = totais.get("GASTO", 0.0)
        return {
            "ganhos": ganhos,
            "gastos": gastos,
            "saldo": ganhos - gastos,
            "serie_diaria": serie_diaria,
            "data_inicio": inicio,
            "data_fim": hoje
        }

    def obter_dados_mes(self, mes, ano):
        prefixo_mes = f"{ano:04d}-{mes:02d}"
        conn = self.db.conectar()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT tipo, SUM(valor) FROM transacoes
            WHERE strftime('%Y-%m', data) = ?
            GROUP BY tipo
        """, (prefixo_mes,))
        totais = dict(cursor.fetchall())
        conn.close()

        ganhos = totais.get("GANHO", 0.0)
        gastos = totais.get("GASTO", 0.0)
        return {
            "ganhos": ganhos,
            "gastos": gastos,
            "saldo": ganhos - gastos,
            "serie_anual": self._buscar_serie_anual(ano)
        }

    def obter_dados_ano(self, ano):
        prefixo_ano = f"{ano:04d}"
        conn = self.db.conectar()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT tipo, SUM(valor) FROM transacoes
            WHERE strftime('%Y', data) = ?
            GROUP BY tipo
        """, (prefixo_ano,))
        totais = dict(cursor.fetchall())
        conn.close()

        ganhos = totais.get("GANHO", 0.0)
        gastos = totais.get("GASTO", 0.0)
        return {
            "ganhos": ganhos,
            "gastos": gastos,
            "saldo": ganhos - gastos,
            "serie_anual": self._buscar_serie_anual(ano)
        }

    def _buscar_serie_anual(self, ano):
        prefixo_ano = f"{ano:04d}"
        conn = self.db.conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT CAST(strftime('%m', data) AS INTEGER) as mes, tipo, SUM(valor)
            FROM transacoes
            WHERE strftime('%Y', data) = ?
            GROUP BY mes, tipo
            ORDER BY mes
        """, (prefixo_ano,))
        dados = cursor.fetchall()
        conn.close()
        return dados
