# KampusBank

Application de gestion bancaire (Python 3.12+, Tkinter), par Tom Galvan et Romain Lautard.

![Page des comptes d'un client](docs/captures/comptes.png)

- [Dossier de conception](docs/dossier_conception.md) ([PDF](docs/dossier_conception.pdf))
- [Diagramme de classes UML](docs/diagramme_classes.md) ([PDF](docs/diagramme_classes.pdf))
- [MCD et MLD](docs/mcd_mld.md), [schéma SQL](sql/schema.sql), [données de test](sql/donnees_test.sql)
- [Préparation de la présentation](docs/presentation.md) ([PDF](docs/presentation.pdf))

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
`python -m pytest -k rg13`. Ceux qui demandent un serveur MySQL sont sautés par défaut.

## Configuration

Tous les paramètres sont dans `kampusbank.toml` : type de persistance, fichier de données,
connexion MySQL, administrateur initial, seuils de blocage après échecs de connexion (RG3),
montant minimum et plafond de retrait.

## Utiliser MySQL (facultatif)

1. Installer le connecteur : `python -m pip install -e ".[mysql]"`
2. Créer la base : `mysql -u root -p -e "source sql/schema.sql"`, ou importer le fichier dans
   phpMyAdmin.
3. Dans `kampusbank.toml`, mettre `type = "mysql"` et compléter `[persistance.mysql]`.
4. Remplir la base avec `python -m kampusbank.demonstration`, ou en important
   `sql/donnees_test.sql` (pas les deux).

Pour lancer aussi les tests MySQL, indiquer un serveur. Ils n'utilisent que la base
`kampusbank_test`, créée puis supprimée à chaque test :

```powershell
$env:KAMPUSBANK_TEST_MYSQL = "root:@localhost:3306"    # utilisateur:mot_de_passe@hote:port
python -m pytest
```

## Architecture

```
src/kampusbank/
├── domaine/      modèle métier, exceptions, validation (ni tkinter ni json)
├── service/      règles de gestion : authentification, session (contrôle d'accès)
├── persistance/  classe abstraite Depot ; versions mémoire, JSON et MySQL
├── ihm/          interface Tkinter en MVC (vues + contrôleurs)
├── config/       lecture de kampusbank.toml
├── assemblage.py     création et injection des dépendances
└── demonstration.py  jeu de données de démonstration
```
