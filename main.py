import sys
import os
from PyQt5 import QtWidgets
from backend.db_manager import DatabaseManager
from backend.financas_service import FinancasService
from frontend.ui_controller import MainWindow

def main():
    app = QtWidgets.QApplication(sys.argv)
    os.makedirs("database", exist_ok=True)

    senha, ok = QtWidgets.QInputDialog.getText(
        None,
        "Cofre Financeiro",
        "Digite sua senha de acesso ao banco criptografado:",
        QtWidgets.QLineEdit.Password
    )

    if not ok or not senha:
        sys.exit()

    try:
        db_manager = DatabaseManager(db_path="database/financas.db", senha=senha)
        service = FinancasService(db_manager)

        janela = MainWindow(service)
        janela.show()
        sys.exit(app.exec_())

    except Exception:
        QtWidgets.QMessageBox.critical(
            None,
            "Acesso Negado",
            "Senha incorreta! Não foi possível descriptografar o banco de dados."
        )
        sys.exit(1)

if __name__ == "__main__":
    main()
