# Diagramme de classes

## Domaine

```mermaid
classDiagram
    class User {
        +int id
        +str nom
        +str prenom
        +str email
        +str telephone
        +str adresse
        +date date_naissance
        +str mot_de_passe_hash
        +bool admin
    }
    class CompteBancaire {
        <<abstract>>
        -int _id
        -int _proprietaire_id
        -str _iban
        -Decimal _solde
        -StatutCompte _statut
        -datetime _date_creation
        +code()* str
        +libelle()* str
        +crediter(montant)
        +debiter(montant)
        +bloquer()
        +debloquer()
    }
    class CompteCourant
    class LivretA
    class PEL
    class Transaction {
        <<frozen>>
        +int id
        +TypeTransaction type
        +Decimal montant
        +datetime date
        +str libelle
        +int compte_source_id
        +int compte_destinataire_id
        +int transaction_annulee_id
        +compte_id() int
        +montant_signe() Decimal
    }
    class StatutCompte {
        <<enumeration>>
        ACTIF
        BLOQUE
    }
    class TypeTransaction {
        <<enumeration>>
        DEPOT
        RETRAIT
        VIREMENT_EMIS
        VIREMENT_RECU
        ANNULATION
    }
    CompteBancaire <|-- CompteCourant
    CompteBancaire <|-- LivretA
    CompteBancaire <|-- PEL
    User "1" --> "*" CompteBancaire : possède
    CompteBancaire "0..1" <-- "*" Transaction : source
    CompteBancaire "0..1" <-- "*" Transaction : destinataire
    CompteBancaire --> StatutCompte
    Transaction --> TypeTransaction
```

## Services et persistance

```mermaid
classDiagram
    class Depot {
        <<abstract>>
        +ajouter_user(user)* User
        +trouver_user(user_id)* User
        +trouver_user_par_email(email)* User
        +mettre_a_jour_user(user)*
        +lister_users()* list
        +supprimer_user(user_id)*
        +ajouter_compte(compte)* CompteBancaire
        +trouver_compte(compte_id)* CompteBancaire
        +trouver_compte_par_iban(iban)* CompteBancaire
        +comptes_du_client(user_id)* list
        +lister_comptes()* list
        +mettre_a_jour_compte(compte)*
        +supprimer_compte(compte_id)*
        +lister_transactions()* list
        +transactions_du_compte(compte_id)* list
        +enregistrer_operation(comptes, transactions)* list
    }
    class Session {
        +ouvrir(utilisateur)
        +fermer()
        +exiger_connexion() User
        +exiger_admin() User
    }
    class AuthService {
        +inscrire(...) User
        +connecter(email, mot_de_passe) User
        +deconnecter()
    }
    class ClientService {
        +mon_profil() User
        +modifier_profil(...) User
    }
    class CompteService {
        +ouvrir_compte(code_type) CompteBancaire
        +mes_comptes() list
        +supprimer_compte(compte_id)
    }
    class OperationService {
        +deposer(compte_id, montant, libelle) Transaction
        +retirer(compte_id, montant, libelle) Transaction
        +virer(source_id, iban, montant, libelle) list
        +virer_entre_mes_comptes(source_id, destinataire_id, montant, libelle) list
    }
    class HistoriqueService {
        +historique(compte_id, type_, debut, fin) list
    }
    class AdminService {
        +lister_clients() list
        +detail_client(client_id) tuple
        +modifier_client(...) User
        +supprimer_client(client_id)
        +rechercher_clients(nom, email, numero_compte) list
        +lister_comptes() list
        +comptes_du_client(client_id) list
        +bloquer_compte(compte_id)
        +debloquer_compte(compte_id)
        +historique_compte(compte_id) list
        +annuler_derniere_operation(compte_id) list
        +statistiques() Statistiques
    }
    class Statistiques {
        <<frozen>>
        +int nb_clients
        +int nb_comptes
        +Decimal total_depots
    }
    AdminService ..> Statistiques
    Depot <|-- DepotMemoire
    DepotMemoire <|-- DepotJson
    Depot <|-- DepotMysql
    AuthService --> Depot
    AuthService --> Session
    ClientService --> Depot
    ClientService --> Session
    CompteService --> Depot
    CompteService --> Session
    OperationService --> Depot
    OperationService --> Session
    HistoriqueService --> Depot
    HistoriqueService --> Session
    AdminService --> Depot
    AdminService --> Session
```

## Interface : contrôleurs

```mermaid
classDiagram
    class Navigateur {
        <<protocol>>
        +afficher_connexion()
        +afficher_inscription()
        +afficher_espace_client()
        +afficher_espace_admin()
        +afficher_erreur(message)
        +afficher_info(message)
        +confirmer(message) bool
    }
    class ServiceAdmin {
        <<protocol>>
    }
    Navigateur <|.. Application
    ServiceAdmin <|.. AdminService
    Application --> Controleurs
    Controleurs *-- ControleurAuth
    Controleurs *-- ControleurClient
    Controleurs *-- ControleurCompte
    Controleurs *-- ControleurOperation
    Controleurs *-- ControleurHistorique
    Controleurs *-- ControleurAdmin
    ControleurAuth --> AuthService
    ControleurClient --> ClientService
    ControleurCompte --> CompteService
    ControleurOperation --> OperationService
    ControleurHistorique --> HistoriqueService
    ControleurHistorique --> CompteService
    ControleurAdmin --> ServiceAdmin
    ControleurAuth --> Navigateur
    ControleurAdmin --> Navigateur
```

## Interface : vues

```mermaid
classDiagram
    Application o-- VueConnexion
    Application o-- VueInscription
    Application o-- VueTableauBord
    Application o-- VueAdmin
    FondTopo <|-- Page
    FondTopo <|-- CarteBancaire
    FondTopo <|-- VueConnexion
    FondTopo <|-- VueInscription
    Espace <|-- VueTableauBord
    Espace <|-- VueAdmin
    Espace o-- Page
    Page <|-- VueComptes
    Page <|-- VueOperations
    Page <|-- VueHistorique
    Page <|-- VueProfil
    Page <|-- PageClients
    Page <|-- PageComptes
    Page <|-- PageStatistiques
```
