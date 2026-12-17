# KampusBank — Dossier de conception

Application de gestion bancaire de bureau, en Python et Tkinter. Ce dossier explique comment
chaque exigence de conception (EC1 à EC10) est respectée et où le voir dans le code. Les chemins
sont donnés depuis `src/kampusbank/`.

## Vue d'ensemble

Un client s'inscrit, ouvre des comptes, dépose, retire et fait des virements. Un administrateur
gère les clients, bloque des comptes, annule la dernière opération d'un compte et consulte les
statistiques.

```mermaid
flowchart LR
    V["ihm/vues<br>(Tkinter)"] --> C["ihm/controleurs"]
    C --> S["service"]
    S --> P["persistance<br>(Depot)"]
    S --> D["domaine"]
    P --> D
    A["assemblage.py"] -.->|crée et relie| C
    A -.-> S
    A -.-> P
    F["config"] -.-> A
```

Exemple : ce qui se passe lors d'un virement.

1. `VueOperations` transmet le texte saisi à `ControleurOperation.virer`.
2. Le contrôleur convertit le montant (`validation.convertir_montant`) et appelle
   `OperationService.virer`.
3. Le service vérifie la connexion, le montant, l'IBAN, le propriétaire du compte, le statut des
   deux comptes et le solde.
4. Le compte source est débité, le destinataire crédité, puis un seul appel au `Depot` enregistre
   les deux comptes et les deux transactions.
5. En cas d'erreur, une exception métier remonte jusqu'au contrôleur, qui affiche son message.

![Espace client](images/espace_client.png)

## EC1 — Découpage en couches

| Sous-paquet | Rôle | Dépend de |
|---|---|---|
| `domaine` | comptes, utilisateurs, transactions, exceptions, validation | rien d'autre dans le projet |
| `service` | règles de gestion, contrôle d'accès | `domaine`, `persistance.depot` (classe abstraite) |
| `persistance` | lecture et enregistrement | `domaine` |
| `ihm` | vues et contrôleurs | `service`, `domaine` |
| `config` | lecture de `kampusbank.toml` | `domaine` (exceptions, validation) |

- Le domaine n'importe ni `tkinter` ni `json`. `bcrypt` est limité à `service/hachage.py`, `json` à
  `persistance/depot_json.py` et `pymysql` à `persistance/depot_mysql.py`.
- L'interface n'importe jamais `persistance` : toute lecture ou modification passe par un service.
- `assemblage.py` est le seul endroit où les objets sont créés et reliés. Chaque classe reçoit ses
  dépendances par son constructeur, sans bibliothèque d'injection.

L'heure est elle aussi injectée (`horloge`, qui vaut `datetime.now` par défaut). Les tests
avancent ainsi de 15 minutes sans attendre, et la démonstration étale ses opérations sur plusieurs
semaines.

## EC2 — Hiérarchie de comptes

```mermaid
classDiagram
    class CompteBancaire {
        <<abstract>>
        -Decimal _solde
        -StatutCompte _statut
        +code()* str
        +libelle()* str
        +crediter(montant)
        +debiter(montant)
        +bloquer()
        +debloquer()
    }
    CompteBancaire <|-- CompteCourant
    CompteBancaire <|-- LivretA
    CompteBancaire <|-- PEL
```

`CompteBancaire` (`domaine/compte_bancaire.py`) est abstraite. Chaque sous-classe définit son
`code()` (enregistré) et son `libelle()` (affiché).

Le registre `TYPES_COMPTE` de `domaine/fabrique_comptes.py` associe chaque code à sa classe, et
`creer_compte` choisit la bonne. Pour ajouter un type de compte, il suffit :

1. d'écrire la sous-classe ;
2. de l'ajouter au registre.

Il apparaît alors dans la liste de l'interface et il est enregistré et relu correctement, en JSON
comme en MySQL. Aucun `if type == "PEL"` n'existe dans le projet. Le registre est volontairement
explicite : on voit d'un coup d'œil les types acceptés.

## EC3 — Encapsulation

Les attributs de `CompteBancaire` sont préfixés par `_` et exposés par des propriétés en lecture
seule : écrire `compte.solde = 1000` lève une erreur. Le solde ne change que par deux méthodes :

```python
def debiter(self, montant: Decimal) -> None:
    self._verifier_actif()                  # RG7
    validation.valider_montant(montant)     # RG17
    if montant > self._solde:
        raise SoldeInsuffisantError(...)    # RG9 : jamais négatif
    self._solde -= montant
```

Aucun service ne peut donc rendre un solde négatif ou modifier un compte bloqué, même par erreur.

`Transaction` (`domaine/transaction.py`) est une `dataclass(frozen=True)` : une ligne d'historique
ne change plus. Elle vérifie à sa création que les comptes renseignés correspondent à son type (pas
de compte source pour un dépôt, par exemple).

## EC4 — Exceptions métier

Toutes les exceptions héritent de `KampusBankError` (`domaine/exceptions.py`).

```mermaid
classDiagram
    direction LR
    Exception <|-- KampusBankError
    KampusBankError <|-- ValidationError
    ValidationError <|-- EmailInvalideError
    ValidationError <|-- MontantInvalideError
    KampusBankError <|-- SoldeInsuffisantError
    KampusBankError <|-- CompteBloqueError
    KampusBankError <|-- AccesRefuseError
    KampusBankError <|-- PersistanceError
```

| Règles | Exceptions principales |
|---|---|
| RG2 | `NonConnecteError`, `AccesRefuseError`, `CompteNonAutoriseError` |
| RG3 | `IdentifiantsInvalidesError`, `CompteUtilisateurBloqueError` |
| RG6, RG7 | `SoldeNonNulError`, `CompteBloqueError` |
| RG8 à RG10 | `MontantMinimumError`, `PlafondDepasseError`, `SoldeInsuffisantError`, `VirementInvalideError` |
| RG13 | `AucuneOperationError`, `AnnulationImpossibleError` |
| RG14 à RG17 | `EmailInvalideError`, `EmailDejaUtiliseError`, `TelephoneInvalideError`, `MotDePasseInvalideError`, `MontantInvalideError` |

Les contrôleurs n'attrapent que `KampusBankError` et affichent son message. Une erreur de
programmation n'est donc pas cachée, et il n'y a aucun `except:` vide. Les erreurs techniques
(disque plein, base injoignable) sont converties en `PersistanceError`, pour que l'utilisateur lise
un message clair.

Après une connexion refusée, le message est le même que l'email soit inconnu ou que le mot de passe
soit faux : il ne révèle pas qui est client.

## EC5 — Validation centralisée

Les règles RG14 à RG17 sont écrites une seule fois, dans `domaine/validation.py`.

| Fonction | Règle | Utilisée par |
|---|---|---|
| `valider_email` | RG14 (format) | inscription, profil, modification par l'administrateur |
| `valider_telephone` | RG15 | les mêmes |
| `valider_mot_de_passe` | RG16 | inscription |
| `valider_montant`, `convertir_montant` | RG17 | comptes, opérations, transactions, configuration |

`valider_infos_personnelles` regroupe les contrôles communs à l'inscription et à la modification
d'un profil. Le client et l'administrateur passent par la même fonction, `enregistrer_profil`
(`service/profil.py`). L'unicité de l'email demande d'interroger les données : elle est donc
vérifiée par les services.

Deux limites techniques sont ajoutées aux règles : 72 octets pour un mot de passe (maximum de
bcrypt) et 13 chiffres avant la virgule pour un montant (colonne `DECIMAL(15, 2)`).

## EC6 — Persistance isolée

```mermaid
classDiagram
    class Depot {
        <<abstract>>
        +ajouter_user(user)* User
        +trouver_compte(compte_id)* CompteBancaire
        +enregistrer_operation(comptes, transactions)* list
    }
    Depot <|-- DepotMemoire
    DepotMemoire <|-- DepotJson
    Depot <|-- DepotMysql
    OperationService --> Depot
    AdminService --> Depot
```

Les services ne connaissent que la classe abstraite `Depot` (`persistance/depot.py`). Le choix se
fait dans `kampusbank.toml` ; `assemblage.py` crée le dépôt correspondant.

- **`DepotMemoire`** ne sauvegarde rien : il sert aux tests.
- **`DepotJson`** est la version par défaut. Il garde les données en mémoire et réécrit le fichier à
  chaque modification.
- **`DepotMysql`** est facultatif. Il a été ajouté sans modifier un seul service. Les valeurs
  passent toujours en paramètres des requêtes, ce qui empêche les injections SQL.

Un même jeu de tests vérifie les trois versions, et la démonstration complète donne les mêmes
comptes et les mêmes transactions en JSON et en MySQL.

**Atomicité d'un virement (RG11).** Elle repose sur deux choix :

1. Un dépôt renvoie des **copies**. Modifier un compte n'a aucun effet tant qu'il n'est pas
   enregistré.
2. `enregistrer_operation` enregistre **tout ou rien** : les deux comptes et les deux transactions
   partent dans le même appel.

En JSON, les données sont écrites dans un fichier temporaire qui remplace l'ancien d'un coup ; si
l'écriture échoue, la mémoire revient à son état précédent. En MySQL, c'est une transaction SQL
(`COMMIT` ou `ROLLBACK`).

Le modèle de la base est décrit dans `docs/mcd_mld.md`.

## EC7 — Configuration externalisée

`kampusbank.toml` contient tous les paramètres variables :

| Section | Paramètres |
|---|---|
| `[persistance]` | type de persistance, fichier JSON, connexion MySQL |
| `[admin_initial]` | administrateur créé au premier lancement |
| `[securite]` | nombre d'échecs et durée de blocage (RG3) |
| `[operations]` | montant minimum et plafond de retrait (RG8 à RG10) |

`config/configuration.py` lit le fichier avec `tomllib` et renvoie une `Configuration` immuable.
Chaque valeur est contrôlée au démarrage. Par exemple, un nombre d'échecs nul ou un plafond
inférieur au minimum lève une `ConfigurationError` qui nomme le paramètre à corriger. Les montants
sont écrits entre guillemets pour être lus en `Decimal`, sans passer par `float`.

Le mot de passe de l'administrateur initial est une valeur de démonstration. Dans un vrai
déploiement, il ne serait pas placé dans le dépôt Git.

## EC8 — Interface séparée du métier

| Élément | Rôle | Fichiers |
|---|---|---|
| Vue | affiche, transmet les saisies | `ihm/vues/` |
| Contrôleur | convertit les saisies, appelle le service, choisit l'écran ou le message | `ihm/controleurs/` |
| Modèle | règles et données | `service/`, `domaine/` |

- Les vues reçoivent des textes prêts à afficher (`ihm/controleurs/presentation.py`) et jamais un
  compte modifiable.
- Les contrôleurs ne connaissent pas Tkinter. Ils parlent à un `Navigateur`
  (`ihm/controleurs/navigation.py`), un `Protocol` que la fenêtre `Application` respecte. Dans les
  tests, un faux navigateur la remplace : les contrôleurs se testent sans ouvrir de fenêtre.
- Le contrôle d'accès (RG2) est dans les services, avec `Session.exiger_connexion` et
  `Session.exiger_admin`. Cacher un bouton ne suffirait pas.

![Espace administrateur](images/espace_admin.png)

## EC9 — Tests automatisés

Le projet compte 366 tests `pytest`. Chaque règle en a au moins un, repérable par son numéro dans le
nom du test (`test_rg9_...`).

| Règles | Fichiers de test principaux |
|---|---|
| RG1 à RG3 | `test_auth.py`, `test_admin.py` |
| RG4 à RG7 | `test_comptes.py`, `test_compte_service.py`, `test_admin.py` |
| RG8 à RG11 | `test_operations.py`, `test_persistance_json.py`, `test_persistance_mysql.py` |
| RG12 | `test_historique.py`, `test_operations.py` |
| RG13 | `test_admin.py` |
| RG14 à RG17 | `test_validation.py`, `test_auth.py`, `test_client_service.py` |

- Chaque test part d'un dépôt vide, créé par les fixtures de `tests/conftest.py` : l'ordre des tests
  ne compte pas.
- Les fichiers JSON de test sont dans `tmp_path`, jamais dans les vraies données.
- `test_vues.py` pilote la vraie fenêtre : saisies, clics et changements d'écran.
- Les 11 tests MySQL sont sautés s'il n'y a pas de serveur. Ils n'utilisent que la base
  `kampusbank_test`.

## EC10 — Lisibilité

- `ruff` vérifie la PEP 8, l'ordre des imports et la présence des docstrings publiques ; ses règles
  sont dans `pyproject.toml`.
- `mypy` en mode strict passe sans erreur sur le code et les tests.
- Les noms du code reprennent ceux du cahier des charges, en français, et les numéros de règles sont
  cités là où elles sont appliquées.

## Choix et limites

Quelques cas ne sont pas précisés par le cahier des charges. Voici ce que nous avons décidé.

| Cas | Décision |
|---|---|
| Supprimer un client | refusé si un de ses comptes a un solde non nul (cohérent avec RG6) |
| Supprimer un compte | son historique est conservé, son numéro n'est jamais réutilisé |
| Annuler un virement (RG13) | les deux comptes sont restaurés ensemble |
| Annuler une annulation | refusé, pour ne pas tourner en boucle |
| Annuler un crédit déjà dépensé, ou sur un compte bloqué | refusé (RG9 et RG7 restent vraies) |
| Somme totale des dépôts | les dépôts annulés ne comptent pas |

**Limites connues.** Les échecs de connexion (RG3) sont comptés en mémoire : relancer l'application
remet le compteur à zéro. Le fichier JSON est réécrit en entier à chaque modification, ce qui
convient à ce volume de données mais pas à une vraie banque. Enfin, l'application est prévue pour un
seul utilisateur à la fois, comme demandé.
