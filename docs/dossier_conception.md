# KampusBank : dossier de conception

**Tom Galvan, Romain Lautard, Gregoire Moncet et Yona Auerbach**

Application de gestion bancaire en Python et Tkinter

## 1. Présentation

KampusBank est une application de bureau avec deux espaces. Le client gère ses comptes : ouverture, dépôt, retrait, virement, historique. L'administrateur supervise la banque : clients, blocage de comptes, annulation d'une opération, statistiques.

![Page des comptes d'un client](captures/comptes.png)

Le code est vérifié par `pytest` et par `mypy` en mode strict, sans erreur.

### Parcours d'une opération

Un retrait traverse toutes les couches. C'est le meilleur résumé de l'architecture :

```mermaid
sequenceDiagram
    actor Client
    participant V as VueOperations
    participant C as ControleurOperation
    participant S as OperationService
    participant K as CompteCourant
    participant D as Depot
    Client->>V: saisit 50 et clique sur Retirer
    V->>C: retirer(compte_id, "50", libelle)
    C->>C: convertir_montant("50")
    C->>S: retirer(compte_id, Decimal("50.00"), libelle)
    S->>D: trouver_compte(compte_id)
    D-->>S: copie du compte
    S->>K: debiter(Decimal("50.00"))
    S->>D: enregistrer_operation([compte], [transaction])
    S-->>C: transaction
    C-->>V: True, et message de confirmation
```

Si une règle est violée, le service ou le compte lève une exception avant l'appel à `enregistrer_operation`. Rien n'est donc enregistré, et le contrôleur affiche le message de l'exception.

## 2. Réponse aux exigences de conception

### EC1 : découpage en couches

Le paquet `kampusbank` contient les cinq sous-paquets demandés. Les dépendances vont toujours de l'extérieur vers le domaine :

```mermaid
flowchart LR
    ihm --> service
    ihm --> domaine
    service --> persistance
    service --> domaine
    persistance --> domaine
    config --> domaine
```

| Couche | Rôle | Ne connaît pas |
| --- | --- | --- |
| `domaine` | Comptes, transactions, utilisateurs, validation, exceptions | Toutes les autres couches, `tkinter`, `json` |
| `service` | Règles de gestion et contrôle d'accès | L'interface, le format de sauvegarde |
| `persistance` | Lecture et écriture des données | Les services, l'interface |
| `ihm` | Vues et contrôleurs | La persistance, la configuration |
| `config` | Lecture de `kampusbank.toml` | L'interface, les services |

L'interface ne déclenche d'opérations que par les services. Elle utilise aussi quelques éléments du domaine, sans rien modifier : les objets à mettre en forme, les exceptions à afficher, et la conversion des textes saisis en dates et en montants.

Un module se place au-dessus des couches : `assemblage.py`. C'est le seul endroit où les objets sont créés et reliés. Chaque classe reçoit ses dépendances par son constructeur, ce qui permet aux tests de lui donner un autre dépôt, une fausse horloge ou un faux navigateur.

### EC2 : hiérarchie de comptes

`CompteBancaire` (`domaine/compte_bancaire.py`) est une classe abstraite. Elle porte tout le comportement commun. Chaque sous-classe ne définit que son code et son libellé.

```mermaid
classDiagram
    class CompteBancaire {
        <<abstract>>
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

Le registre `TYPES_COMPTE` (`domaine/fabrique_comptes.py`) associe chaque code à sa classe. La fonction `creer_compte` s'en sert pour instancier la bonne sous-classe, par exemple à la relecture du fichier JSON. L'interface demande la liste des types au service.

**Ajouter un type de compte** demande donc une sous-classe et une entrée dans le registre. Aucun service et aucune vue ne change, et il n'y a nulle part de test du genre `if type == "PEL"`. Le test `test_ajouter_un_type_de_compte_sans_toucher_au_reste` le prouve en ajoutant un « compte jeune ».

### EC3 : encapsulation

Les attributs d'un compte sont préfixés par `_` et lus par des propriétés sans mutateur. Écrire `compte.solde = 100` lève une erreur. Le solde ne change que par deux méthodes :

```python
def debiter(self, montant: Decimal) -> None:
    self._verifier_actif()                  # RG7
    validation.valider_montant(montant)     # RG17
    if montant > self._solde:
        raise SoldeInsuffisantError(...)    # RG9
    self._solde -= montant
```

Un compte protège lui-même son état : même un service mal écrit ne pourrait pas rendre un solde négatif. `Transaction` va plus loin. C'est une `dataclass(frozen=True)`, donc une ligne d'historique ne peut plus être modifiée après sa création.

### EC4 : exceptions métier

Toutes les exceptions sont dans `domaine/exceptions.py` et dérivent de `KampusBankError`. Chacune porte un message écrit pour l'utilisateur.

| Famille | Exemples |
| --- | --- |
| Validation | `EmailInvalideError`, `MontantInvalideError`, `DateInvalideError` |
| Accès | `IdentifiantsInvalidesError`, `CompteUtilisateurBloqueError`, `AccesRefuseError` |
| Comptes | `CompteBloqueError`, `SoldeNonNulError`, `CompteIntrouvableError` |
| Opérations | `SoldeInsuffisantError`, `PlafondDepasseError`, `AnnulationImpossibleError` |
| Technique | `PersistanceError`, `ConfigurationError` |

Les contrôleurs attrapent `KampusBankError`, et elle seule, puis affichent le message. Une erreur de programmation n'est donc jamais masquée. Il n'y a aucun `except:` vide dans le projet.

### EC5 : validation centralisée

Les règles RG14 à RG17 sont écrites une seule fois, dans `domaine/validation.py`. Elles sont réutilisées à quatre endroits :

- l'inscription (`service/auth_service.py`) ;
- la modification du profil, par le client ou par l'administrateur (`service/profil.py`, partagé par les deux) ;
- les opérations et les comptes (`valider_montant`) ;
- la lecture des montants de la configuration.

Deux limites techniques s'ajoutent à ces règles : 72 octets pour un mot de passe (maximum de bcrypt) et 13 chiffres avant la virgule pour un montant (taille de la colonne MySQL).

L'unicité de l'email fait exception. Elle demande d'interroger le dépôt, donc elle est vérifiée par les services et non par le domaine.

### EC6 : persistance isolée

Les services ne connaissent que la classe abstraite `Depot` (`persistance/depot.py`).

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
    CompteService --> Depot
    AdminService --> Depot
```

- `DepotMemoire` garde tout en mémoire et sert surtout aux tests.
- `DepotJson` en hérite et réécrit le fichier après chaque modification. C'est la version par défaut.
- `DepotMysql` est facultatif et se choisit dans `kampusbank.toml`. Chaque opération est une transaction SQL, validée ou annulée en entier.

**Les objets renvoyés sont des copies.** Modifier un compte n'a aucun effet tant qu'il n'est pas enregistré. C'est la base de l'atomicité des virements (RG11) : le service modifie deux copies, puis `enregistrer_operation` enregistre les deux comptes et les deux transactions en un seul appel.

**Le fichier ne peut pas être à moitié écrit.** `DepotJson` écrit dans un fichier temporaire, puis remplace l'ancien d'un coup. Si l'écriture échoue, la mémoire revient à son état précédent.

Les montants sont enregistrés en texte (`"150.50"`), car un nombre JSON serait relu en `float`. Ajouter un autre stockage demande une nouvelle sous-classe et une entrée dans `FABRIQUES_DEPOT`. C'est ainsi que MySQL a été ajouté, sans modifier un seul service. Les mêmes tests vérifient les trois dépôts. Le modèle de la base est décrit dans `docs/mcd_mld.md`.

### EC7 : configuration externalisée

`kampusbank.toml` contient les paramètres variables : type de persistance, fichier de données, connexion MySQL, administrateur initial, seuils de la RG3, montant minimum et plafond de retrait.

Le module `config/configuration.py` le lit avec `tomllib` et produit un objet `Configuration` immuable. Toutes les valeurs sont vérifiées au démarrage. Si l'une d'elles est absente ou incorrecte, l'application s'arrête avec un message qui nomme le paramètre à corriger. Les montants y sont écrits en texte, pour être lus en `Decimal` sans passer par `float`.

### EC8 : interface séparée du métier

L'interface suit le modèle MVC, avec trois rôles bien distincts :

- **Les vues** (`ihm/vues`) affichent et transmettent les saisies sous forme de texte brut. Elles ne contiennent aucune règle de gestion.
- **Les contrôleurs** (`ihm/controleurs`) convertissent les saisies, appellent un service, puis demandent l'affichage du résultat ou de l'erreur.
- **Le module `presentation.py`** transforme les objets du domaine en lignes de texte prêtes à afficher (`1 234,50 €`, `17/05/2000`).

```mermaid
classDiagram
    class Navigateur {
        <<protocol>>
        +afficher_espace_client()
        +afficher_espace_admin()
        +afficher_erreur(message)
        +confirmer(message) bool
    }
    Navigateur <|.. Application
    Navigateur <|.. FauxNavigateur
    ControleurOperation --> Navigateur
    ControleurOperation --> OperationService
    VueOperations --> ControleurOperation
```

Les contrôleurs ne connaissent pas Tkinter. Ils parlent à un `Navigateur`, un protocole que la fenêtre `Application` respecte. Dans les tests, un `FauxNavigateur` prend sa place et note ce qu'on lui demande d'afficher, ce qui évite d'ouvrir une fenêtre.

De même, `ControleurAdmin` dépend du protocole `ServiceAdmin`. Ce contrat a permis de développer l'interface d'administration et le service en parallèle, chacun de son côté.

![Espace administrateur](captures/admin_comptes.png)

Le fond topographique est calculé en Python pur dans `ihm/vues/relief.py`, sans Tkinter, ce qui le rend testable : un bruit de Perlin donne un relief, et l'algorithme *marching squares* en extrait les courbes de niveau. `fond_topo.py` ne fait que les dessiner.

### EC9 : tests automatisés

Chaque règle de gestion a au moins un test qui porte son numéro, par exemple `test_rg6_suppression_refusee_si_solde_non_nul`. La commande `pytest -k rg6` lance ceux d'une seule règle.

| Règles | Sujet | Fichiers de test |
| --- | --- | --- |
| RG1 à RG3 | Mots de passe, accès, blocage après 5 échecs | `test_auth.py`, `test_admin.py` |
| RG4 à RG7 | IBAN, plusieurs comptes, suppression, blocage | `test_comptes.py`, `test_compte_service.py` |
| RG8 à RG11 | Dépôt, retrait, virement, atomicité | `test_operations.py`, `test_persistance_json.py`, `test_persistance_mysql.py` |
| RG12 | Historique et filtres | `test_historique.py`, `test_operations.py` |
| RG13 | Annulation | `test_admin.py` |
| RG14 à RG17 | Validation des données | `test_validation.py`, `test_auth.py` |

Les tests sont indépendants : chacun reçoit des objets neufs, fournis par les *fixtures* de `conftest.py`. Le vrai fichier de données n'est jamais utilisé, car les tests de sauvegarde écrivent dans `tmp_path`. Une fausse horloge permet de tester le blocage de 15 minutes sans attendre.

Les tests MySQL sont sautés s'il n'y a pas de serveur. Ils n'utilisent qu'une base temporaire.

`test_vues.py` complète l'ensemble. Il ouvre la vraie fenêtre, remplit les champs et clique sur les boutons, de l'inscription jusqu'à l'annulation d'une opération par l'administrateur.

### EC10 : lisibilité

Le code suit la PEP 8. Il est annoté partout et vérifié par `mypy` en mode `strict` et par `ruff`. Les classes et les méthodes publiques ont une docstring courte, qui cite la règle concernée quand il y en a une. Les noms sont en français, comme dans le cahier des charges : on retrouve dans le code les mots de l'énoncé.

## 3. Choix à expliquer

**Annulation d'un virement (RG13).** Un virement concerne deux comptes. L'annuler d'un seul côté créerait ou détruirait de l'argent. Le service annule donc les deux côtés ensemble. Il refuse si le destinataire a déjà dépensé l'argent, si l'un des comptes est bloqué ou si la dernière opération est déjà une annulation.

**Historique conservé.** Supprimer un compte n'efface pas ses transactions. Le dépôt ne réutilise jamais l'identifiant d'un compte supprimé, sinon un nouveau compte hériterait de l'historique de l'ancien.

**Suppression d'un client.** Elle est refusée tant qu'un de ses comptes contient de l'argent, pour rester cohérente avec la RG6.

**Somme des dépôts.** Les statistiques ne comptent pas les dépôts annulés.

**Limite connue.** Le compteur d'échecs de connexion (RG3) est gardé en mémoire. Relancer l'application le remet à zéro.

## 4. Organisation du travail

Le projet a suivi les quatre jalons. À partir du jalon 3, Romain a pris en charge le service d'administration et la sauvegarde JSON, et Tom l'interface d'administration et le design. Les deux parties ont été développées sur des branches séparées, `jalon3-back` et `jalon3-front`, puis fusionnées dans `master`.

Pour la présentation, chaque membre prend en charge une partie du projet :

| Membre | Partie présentée | Fichiers principaux |
| --- | --- | --- |
| Yona | Inscription, connexion et validation des saisies | `domaine/validation.py`, `domaine/user.py`, `ihm/vues/vue_connexion.py` |
| Gregoire | Types de compte, dépôt, retrait et virement | `domaine/compte_bancaire.py`, `domaine/fabrique_comptes.py`, `service/operation_service.py` |
| Tom | Interface, modèle MVC et espace administrateur | `ihm/` |
| Romain | Sauvegarde JSON et MySQL, annulation, assemblage | `persistance/`, `service/admin_service.py`, `assemblage.py` |

Le diagramme de classes complet est un document séparé : `docs/diagramme_classes.md`, avec une version PDF.
