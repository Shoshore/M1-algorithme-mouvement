# Interpréteur Python (Miniconda WSL)
PYTHON := /home/cleme/miniconda3/bin/python

# Dossier contenant les scripts
SRC_DIR := src

# Fichiers Python
MAIN := $(SRC_DIR)/main.py


# Commande pour exécuter le script principal
run:
	$(PYTHON) $(MAIN)

# Nettoyer fichiers temporaires (__pycache__)
clean:
	@echo "Suppression des fichiers __pycache__..."
	find $(SRC_DIR) -type d -name "__pycache__" -exec rm -rf {} +

# Tout : installer et exécuter
all: install run
