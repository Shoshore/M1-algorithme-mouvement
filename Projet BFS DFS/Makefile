# Interpréteur Python (Miniconda WSL)
PYTHON := /home/cleme/miniconda3/bin/python

# Dossier contenant les scripts
SRC_DIR := src

# Fichiers Python
MAIN := $(SRC_DIR)/main.py
DFS := $(SRC_DIR)/dfs.py
BFS := $(SRC_DIR)/bfs.py

# Dossier data
DATA_DIR := data

# Commande pour exécuter le script principal
run:
	@echo "Exécution de main.py avec Python Miniconda..."
	$(PYTHON) $(MAIN)

# Nettoyer fichiers temporaires (__pycache__)
clean:
	@echo "Suppression des fichiers __pycache__..."
	find $(SRC_DIR) -type d -name "__pycache__" -exec rm -rf {} +

# Installer les dépendances (matplotlib, etc.)
install:
	@echo "Installation des dépendances..."
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install matplotlib

# Tout : installer et exécuter
all: install run
