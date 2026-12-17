-- Schéma MySQL de KampusBank (MySQL 8.0.16+ ou MariaDB 10.4+).
-- Utilisation : mysql -u root -p -e "source sql/schema.sql"   (ou phpMyAdmin, onglet Importer)

CREATE DATABASE IF NOT EXISTS kampusbank CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE kampusbank;

CREATE TABLE users (
    id                INT          NOT NULL AUTO_INCREMENT,
    nom               VARCHAR(100) NOT NULL,
    prenom            VARCHAR(100) NOT NULL,
    email             VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
    telephone         CHAR(10)     NOT NULL,
    adresse           VARCHAR(255) NOT NULL,
    date_naissance    DATE         NOT NULL,
    mot_de_passe_hash CHAR(60)     NOT NULL,                -- RG1 : bcrypt, jamais en clair
    admin             BOOLEAN      NOT NULL DEFAULT FALSE,
    PRIMARY KEY (id),
    UNIQUE KEY uk_users_email (email)                       -- RG14
) ENGINE = InnoDB;

CREATE TABLE comptes_bancaires (
    id              INT            NOT NULL AUTO_INCREMENT,
    proprietaire_id INT            NOT NULL,
    iban            CHAR(33)       NOT NULL,
    type            VARCHAR(20)    NOT NULL,                -- texte et non ENUM : extensible (EC2)
    solde           DECIMAL(15, 2) NOT NULL DEFAULT 0.00,   -- exact, jamais FLOAT
    statut          ENUM ('ACTIF', 'BLOQUE') NOT NULL DEFAULT 'ACTIF',
    date_creation   DATETIME(6)    NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_comptes_iban (iban),                      -- RG4
    CONSTRAINT ck_comptes_solde CHECK (solde >= 0),         -- RG9
    CONSTRAINT fk_comptes_proprietaire FOREIGN KEY (proprietaire_id)
        REFERENCES users (id) ON DELETE CASCADE
) ENGINE = InnoDB;

-- compte_source_id et compte_destinataire_id désignent des comptes_bancaires, mais sans
-- clé étrangère : l'historique est conservé après la suppression d'un compte.
CREATE TABLE transactions (
    id                     INT            NOT NULL AUTO_INCREMENT,
    compte_source_id       INT            NULL,             -- vide pour un dépôt
    compte_destinataire_id INT            NULL,             -- vide pour un retrait
    type                   ENUM ('DEPOT', 'RETRAIT', 'VIREMENT_EMIS', 'VIREMENT_RECU',
                                 'ANNULATION') NOT NULL,
    montant                DECIMAL(15, 2) NOT NULL,
    libelle                VARCHAR(255)   NOT NULL DEFAULT '',
    date                   DATETIME(6)    NOT NULL,
    transaction_annulee_id INT            NULL,             -- RG13
    PRIMARY KEY (id),
    KEY idx_transactions_source (compte_source_id),
    KEY idx_transactions_destinataire (compte_destinataire_id),
    CONSTRAINT ck_transactions_montant CHECK (montant > 0), -- RG17
    CONSTRAINT fk_transactions_annulee FOREIGN KEY (transaction_annulee_id)
        REFERENCES transactions (id)
) ENGINE = InnoDB;
