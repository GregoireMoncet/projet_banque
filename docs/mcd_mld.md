# Modèle de données (persistance MySQL)

Script de création : [`sql/schema.sql`](../sql/schema.sql).
Données de test : [`sql/donnees_test.sql`](../sql/donnees_test.sql).

## MCD

```mermaid
erDiagram
    CLIENT ||--o{ COMPTE : "possède"
    COMPTE |o--o{ TRANSACTION : "est source de"
    COMPTE |o--o{ TRANSACTION : "est destinataire de"
    TRANSACTION |o--o| TRANSACTION : "annule"
    CLIENT {
        int id PK
        string nom
        string prenom
        string email UK
        string telephone
        string adresse
        date date_naissance
        string mot_de_passe_hash
        bool admin
    }
    COMPTE {
        int id PK
        string iban UK
        string type
        decimal solde
        string statut
        datetime date_creation
    }
    TRANSACTION {
        int id PK
        string type
        decimal montant
        string libelle
        datetime date
    }
```

| Association | Cardinalités | Lecture |
|---|---|---|
| possède | CLIENT 0,N — 1,1 COMPTE | un client a plusieurs comptes (RG5), un compte a un seul propriétaire |
| est source de | COMPTE 0,N — 0,1 TRANSACTION | vide pour un dépôt |
| est destinataire de | COMPTE 0,N — 0,1 TRANSACTION | vide pour un retrait |
| annule | TRANSACTION 0,1 — 0,1 TRANSACTION | une annulation désigne l'opération annulée (RG13) |

## MLD

Clé primaire en **gras**, clé étrangère précédée de #.

- users (**id**, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
  - email unique (RG14)
- comptes_bancaires (**id**, #proprietaire_id → users.id, iban, type, solde, statut, date_creation)
  - iban unique (RG4), solde ≥ 0 (RG9)
- transactions (**id**, compte_source_id, compte_destinataire_id, type, montant, libelle, date,
  #transaction_annulee_id → transactions.id)
  - montant > 0 (RG17)

## Choix

- **Pas de clé étrangère vers les comptes dans `transactions`.** Un compte vide peut être supprimé
  (RG6), mais son historique doit rester : l'autre compte d'un virement y fait encore référence.
  Les deux colonnes sont indexées pour garder des recherches rapides.
- **`DECIMAL(15, 2)`** pour les montants : valeur exacte, lue en `Decimal` par Python.
- **`type` du compte en texte** et non en `ENUM` : ajouter un type de compte ne demande pas de
  modifier la base (EC2).
- **Les règles restent dans le code Python.** Les contraintes de la base (`UNIQUE`, `CHECK`) sont
  une seconde protection, pas le seul endroit où elles sont vérifiées.
