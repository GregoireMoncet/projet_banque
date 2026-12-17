# KampusBank

Application de gestion bancaire (Python 3.12+, Tkinter), par Tom Galvan et Romain Lautard.

![Page des comptes d'un client](docs/captures/comptes.png)

- [Dossier de conception](docs/dossier_conception.md) ([PDF](docs/dossier_conception.pdf))
- [Diagramme de classes UML](docs/diagramme_classes.md) ([PDF](docs/diagramme_classes.pdf))

## Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

> Sous Windows, si `pip`, `pytest`, etc. sont bloqués par une stratégie de sécurité,
> passer par `python -m <outil>` comme ci-dessous.

## Lancement

```powershell
python -m kampusbank
```

Au premier lancement, l'administrateur défini dans `kampusbank.toml` (section `[admin_initial]`)
est créé automatiquement. Les commandes se lancent depuis la racine du projet, où se trouve
`kampusbank.toml`.

## Données de démonstration

```powershell
python -m kampusbank.demonstration
```

Crée 5 clients, 11 comptes et 52 transactions dans la persistance configurée, puis affiche les
emails. Le mot de passe de tous les clients est `Demo1234`. La commande refuse de s'exécuter si
des clients existent déjà : pour repartir de zéro, supprimer d'abord `data/kampusbank.json`.

## Tests et qualité

```powershell
python -m pytest
python -m mypy src tests
python -m ruff check .
```

Les tests d'une seule règle de gestion se lancent avec `-k`, par exemple
`python -m pytest -k rg13`.

## Configuration

Tous les paramètres sont dans `kampusbank.toml` : type de persistance, fichier de données,
administrateur initial, seuils de blocage après échecs de connexion (RG3).

## Architecture

```
src/kampusbank/
├── domaine/      modèle métier, exceptions, validation (ni tkinter ni json)
├── service/      règles de gestion : authentification, session (contrôle d'accès)
├── persistance/  classe abstraite Depot et ses implémentations
├── ihm/          interface Tkinter en MVC (vues + contrôleurs)
├── config/       lecture de kampusbank.toml
├── assemblage.py     création et injection des dépendances
└── demonstration.py  jeu de données de démonstration
```
