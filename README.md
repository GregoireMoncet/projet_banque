# KampusBank

Application de gestion bancaire de bureau (Python 3.12+, Tkinter) : espace client (comptes,
dépôts, retraits, virements, historique) et espace administrateur (clients, blocage, annulation,
statistiques).

## Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

> Sous Windows, si l'activation ou `pip` sont bloqués par une stratégie de sécurité, se passer
> d'activation et lancer chaque commande avec `.venv\Scripts\python -m ...`.

## Lancement

```powershell
python -m kampusbank.demo    # facultatif : crée les données de démonstration
python -m kampusbank
```

Les commandes se lancent depuis la racine du projet, où se trouve `kampusbank.toml`.

| Compte de démonstration | Email | Mot de passe |
|---|---|---|
| Administrateur | `admin@kampusbank.fr` | `Admin1234` |
| Clients | `alice@`, `hugo@`, `ines@`, `karim@`, `lea@`, `tom@exemple.fr` | `Demo1234` |

L'administrateur est créé au premier lancement, même sans la démonstration. Pour repartir de zéro,
supprimer `data/kampusbank.json`.

## Tests et qualité

```powershell
python -m pytest
python -m mypy src tests
python -m ruff check .
```

Les tests qui demandent un serveur MySQL sont sautés par défaut (voir ci-dessous).

## Configuration

Tous les paramètres sont dans `kampusbank.toml` : type de persistance, fichier de données,
connexion MySQL, administrateur initial, seuils de blocage (RG3), montants minimum et plafond.

## Utiliser MySQL (facultatif)

1. Installer le connecteur : `python -m pip install -e ".[mysql]"`
2. Créer la base : `mysql -u root -p -e "source sql/schema.sql"`, ou importer le fichier dans
   phpMyAdmin.
3. Dans `kampusbank.toml`, mettre `type = "mysql"` et compléter `[persistance.mysql]`.
4. Remplir la base avec `python -m kampusbank.demo`, ou en important `sql/donnees_test.sql`
   (pas les deux).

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
├── service/      règles de gestion et contrôle d'accès
├── persistance/  classe abstraite Depot ; versions mémoire, JSON et MySQL
├── ihm/          interface Tkinter en MVC (vues + contrôleurs)
├── config/       lecture de kampusbank.toml
├── assemblage.py création et injection des dépendances
└── demo.py       données de démonstration
```

## Documents

- [Dossier de conception](docs/dossier_conception.md) ([PDF](docs/dossier_conception.pdf))
- [Diagramme de classes UML](docs/diagramme_classes.md)
- [MCD et MLD](docs/mcd_mld.md), [schéma SQL](sql/schema.sql), [données de test](sql/donnees_test.sql)
- [Préparation de la présentation](docs/presentation.md)
