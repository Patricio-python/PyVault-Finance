# 🔐 PyVault Finance

Aplicação desktop para controle financeiro pessoal desenvolvida em **Python**, focada em privacidade de dados, clareza visual e arquitetura modular com separação entre **Backend** e **Frontend**.

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PyQt5-Desktop_UI-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PyQt5" />
  <img src="https://img.shields.io/badge/SQLCipher-AES--256_Encrypted-1E3A8A?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLCipher" />
  <img src="https://img.shields.io/badge/Matplotlib-Data_Viz-11557c?style=for-the-badge" alt="Matplotlib" />
</p>

## 🎯 Sobre o Projeto

O **PyVault Finance** permite registrar receitas (salário, bônus, serviços extras) e despesas (contas fixas, alimentação, etc.), oferecendo acompanhamento visual imediato do saldo. 

Diferente de planilhas comuns ou bancos SQLite abertos, todas as movimentações são armazenadas localmente em um banco **SQLCipher criptografado com AES-256**, exigindo uma chave mestra do usuário a cada inicialização.

### ✨ Funcionalidades Principais
* **Segurança por Criptografia:** Banco de dados protegido via `PRAGMA key` no SQLCipher; a senha nunca é salva em disco.
* **Filtros Temporais Inteligentes:**
  * **Últimos 30 dias:** Balanço e evolução diária em linha contínua.
  * **Mês específico:** Comparativo mensal + contexto anual completo.
  * **Ano específico:** Consolidado anual e evolução mês a mês (Jan–Dez).
* **UI/UX Orientada à Psicologia das Cores:** Interface responsiva construída no Qt Designer com feedback visual dinâmico para saldo positivo e negativo.
* **Arquitetura Desacoplada:** Regras de negócio e persistência totalmente isoladas da camada gráfica.

---

## 🏗️ Arquitetura do Projeto

```text
pyvault-finance/
├── main.py                  # Ponto de entrada e autenticação do cofre
├── database/                # Gerado automaticamente (financas.db criptografado)
├── backend/
│   ├── __init__.py
│   ├── db_manager.py        # Gerenciamento de conexão e schema SQLCipher
│   └── financas_service.py  # Regras de negócio, agregações e filtros
└── frontend/
    ├── __init__.py
    ├── main_window.ui       # Interface responsiva criada no Qt Designer
    └── ui_controller.py     # Controlador de eventos e renderização Matplotlib
```

---

## 🚀 Como Executar Localmente

### 1. Clone o repositório
```bash
git clone https://github.com
cd pyvault-finance
```

### 2. Crie e ative um ambiente virtual (recomendado)
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install PyQt5 sqlcipher3-wheels matplotlib numpy
```

### 4. Execute a aplicação
```bash
python main.py
```
> **Nota:** Na primeira execução, a senha digitada será usada para criar e criptografar o arquivo `database/financas.db`. Utilize a mesma senha nos acessos seguintes.

---

## 🛠️ Tecnologias Utilizadas
* **Linguagem:** Python 3
* **Interface Gráfica (GUI):** PyQt5 & Qt Designer (`.ui` carregado dinamicamente via `uic`)
* **Banco de Dados & Segurança:** SQLCipher (`sqlcipher3-wheels`)
* **Visualização de Dados:** Matplotlib & NumPy
