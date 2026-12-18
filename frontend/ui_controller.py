import os
from datetime import timedelta
import numpy as np
from PyQt5 import QtWidgets, QtCore, uic
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, service):
        super().__init__()
        self.service = service

        ui_path = os.path.join(os.path.dirname(__file__), "main_window.ui")
        uic.loadUi(ui_path, self)

        self._configurar_estado_inicial()
        self._configurar_graficos()
        self._conectar_eventos()
        self.atualizar_visibilidade_filtros()
        self.atualizar_tela()

    def _configurar_estado_inicial(self):
        # Define a data atual no calendário do formulário e nos combos de consulta
        hoje = QtCore.QDate.currentDate()
        self.input_data.setDate(hoje)
        self.combo_mes.setCurrentIndex(hoje.month() - 1)
        self.combo_ano.setCurrentText(str(hoje.year()))

    def _configurar_graficos(self):
        self.fig_esq = Figure(figsize=(4, 3), dpi=100)
        self.fig_esq.patch.set_facecolor("#FFFFFF")
        self.canvas_esq = FigureCanvas(self.fig_esq)
        layout_esq = QtWidgets.QVBoxLayout(self.widget_grafico_mes)
        layout_esq.setContentsMargins(8, 8, 8, 8)
        layout_esq.addWidget(self.canvas_esq)

        self.fig_dir = Figure(figsize=(7, 3), dpi=100)
        self.fig_dir.patch.set_facecolor("#FFFFFF")
        self.canvas_dir = FigureCanvas(self.fig_dir)
        layout_dir = QtWidgets.QVBoxLayout(self.widget_grafico_ano)
        layout_dir.setContentsMargins(8, 8, 8, 8)
        layout_dir.addWidget(self.canvas_dir)

    def _conectar_eventos(self):
        self.btn_adicionar.clicked.connect(self.salvar_lancamento)
        self.combo_modo_filtro.currentIndexChanged.connect(self._ao_mudar_modo)
        self.combo_mes.currentIndexChanged.connect(self.atualizar_tela)
        self.combo_ano.currentIndexChanged.connect(self.atualizar_tela)

    def _ao_mudar_modo(self):
        self.atualizar_visibilidade_filtros()
        self.atualizar_tela()

    def atualizar_visibilidade_filtros(self):
        modo = self.combo_modo_filtro.currentText()
        if modo == "Últimos 30 dias":
            self.combo_mes.setVisible(False)
            self.combo_ano.setVisible(False)
        elif modo == "Mês específico":
            self.combo_mes.setVisible(True)
            self.combo_ano.setVisible(True)
        elif modo == "Ano específico":
            self.combo_mes.setVisible(False)
            self.combo_ano.setVisible(True)

    def salvar_lancamento(self):
        data_iso = self.input_data.date().toString("yyyy-MM-dd")
        tipo = self.combo_tipo.currentText()
        categoria = self.combo_categoria.currentText().strip()
        descricao = self.input_descricao.text().strip()
        valor = self.input_valor.value()

        if not categoria or valor <= 0:
            QtWidgets.QMessageBox.warning(
                self, "Atenção", "Informe uma categoria válida e um valor maior que zero."
            )
            return

        self.service.adicionar_transacao(data_iso, tipo, categoria, descricao, valor)

        self.input_descricao.clear()
        self.input_valor.setValue(0.0)
        self.atualizar_tela()

    def atualizar_tela(self):
        modo = self.combo_modo_filtro.currentText()
        mes = self.combo_mes.currentIndex() + 1
        ano = int(self.combo_ano.currentText())

        if modo == "Últimos 30 dias":
            dados = self.service.obter_dados_ultimos_30_dias()
            self._atualizar_kpis(dados["ganhos"], dados["gastos"], dados["saldo"])
            self._desenhar_balanco(dados["ganhos"], dados["gastos"], "Balanço (Últimos 30 dias)")
            self._desenhar_evolucao_30_dias(dados["serie_diaria"], dados["data_inicio"], dados["data_fim"])

        elif modo == "Mês específico":
            dados = self.service.obter_dados_mes(mes, ano)
            nome_mes = self.combo_mes.currentText()
            self._atualizar_kpis(dados["ganhos"], dados["gastos"], dados["saldo"])
            self._desenhar_balanco(dados["ganhos"], dados["gastos"], f"Balanço ({nome_mes}/{ano})")
            self._desenhar_evolucao_anual(dados["serie_anual"], ano)

        elif modo == "Ano específico":
            dados = self.service.obter_dados_ano(ano)
            self._atualizar_kpis(dados["ganhos"], dados["gastos"], dados["saldo"])
            self._desenhar_balanco(dados["ganhos"], dados["gastos"], f"Balanço Total ({ano})")
            self._desenhar_evolucao_anual(dados["serie_anual"], ano)

    def _atualizar_kpis(self, ganhos, gastos, saldo):
        self.lbl_ganhos.setText(f"Ganhos: R$ {ganhos:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        self.lbl_gastos.setText(f"Gastos: R$ {gastos:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        
        saldo_fmt = f"Saldo: R$ {saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        self.lbl_saldo.setText(saldo_fmt)

        cor_saldo = "#10B981" if saldo >= 0 else "#EF4444"
        self.lbl_saldo.setStyleSheet(f"""
            background-color: #FFFFFF;
            color: {cor_saldo};
            border-left: 6px solid {cor_saldo};
            border-radius: 8px;
            padding: 16px;
            font-size: 18px;
            font-weight: bold;
        """)

    def _desenhar_balanco(self, ganhos, gastos, titulo):
        self.fig_esq.clear()
        ax = self.fig_esq.add_subplot(111)
        ax.set_facecolor("#FFFFFF")

        categorias = ["Ganhos", "Gastos"]
        valores = [ganhos, gastos]
        cores = ["#10B981", "#EF4444"]

        barras = ax.bar(categorias, valores, color=cores, width=0.45)
        ax.set_title(titulo, fontsize=11, fontweight="bold", color="#1F2937")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        for barra in barras:
            altura = barra.get_height()
            ax.annotate(
                f"R$ {altura:.0f}",
                xy=(barra.get_x() + barra.get_width() / 2, altura),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center", va="bottom", fontsize=9, color="#1F2937"
            )

        self.fig_esq.tight_layout()
        self.canvas_esq.draw()

    def _desenhar_evolucao_30_dias(self, serie_diaria, data_inicio, data_fim):
        self.fig_dir.clear()
        ax = self.fig_dir.add_subplot(111)
        ax.set_facecolor("#FFFFFF")

        dias = []
        mapa_ganhos = {}
        mapa_gastos = {}

        atual = data_inicio
        while atual <= data_fim:
            iso = atual.strftime("%Y-%m-%d")
            dias.append(atual.strftime("%d/%m"))
            mapa_ganhos[iso] = 0.0
            mapa_gastos[iso] = 0.0
            atual += timedelta(days=1)

        for data_iso, tipo, total in serie_diaria:
            if tipo == "GANHO" and data_iso in mapa_ganhos:
                mapa_ganhos[data_iso] = total
            elif tipo == "GASTO" and data_iso in mapa_gastos:
                mapa_gastos[data_iso] = total

        x = np.arange(len(dias))
        ax.plot(x, list(mapa_ganhos.values()), label="Ganhos", color="#10B981", marker="o", linewidth=2, markersize=4)
        ax.plot(x, list(mapa_gastos.values()), label="Gastos", color="#EF4444", marker="o", linewidth=2, markersize=4)

        ax.set_title("Movimentação Diária (Últimos 30 dias)", fontsize=11, fontweight="bold", color="#1F2937")
        ax.set_xticks(x[::3])
        ax.set_xticklabels(dias[::3], rotation=30, fontsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend()

        self.fig_dir.tight_layout()
        self.canvas_dir.draw()

    def _desenhar_evolucao_anual(self, serie_anual, ano):
        self.fig_dir.clear()
        ax = self.fig_dir.add_subplot(111)
        ax.set_facecolor("#FFFFFF")

        ganhos_mes = [0.0] * 12
        gastos_mes = [0.0] * 12

        for mes, tipo, total in serie_anual:
            idx = mes - 1
            if 0 <= idx < 12:
                if tipo == "GANHO":
                    ganhos_mes[idx] = total
                elif tipo == "GASTO":
                    gastos_mes[idx] = total

        x = np.arange(12)
        largura = 0.36
        meses_abrev = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]

        ax.bar(x - largura / 2, ganhos_mes, largura, label="Ganhos", color="#10B981")
        ax.bar(x + largura / 2, gastos_mes, largura, label="Gastos", color="#EF4444")

        ax.set_title(f"Evolução Mensal ({ano})", fontsize=11, fontweight="bold", color="#1F2937")
        ax.set_xticks(x)
        ax.set_xticklabels(meses_abrev, fontsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend()

        self.fig_dir.tight_layout()
        self.canvas_dir.draw()
