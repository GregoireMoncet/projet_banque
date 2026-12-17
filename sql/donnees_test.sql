-- Données de test de KampusBank, à charger après schema.sql dans une base vide :
--   mysql -u root -p -e "source sql/donnees_test.sql"   (ou phpMyAdmin, onglet Importer)
-- Contenu identique à « python -m kampusbank.demo » : 1 administrateur, 6 clients,
-- 12 comptes et 37 transactions.
-- Mots de passe (hachés ici avec bcrypt) : Admin1234 pour admin@kampusbank.fr,
-- Demo1234 pour tous les clients.

SET NAMES utf8mb4;
USE kampusbank;

INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (1,'Admin','KampusBank','admin@kampusbank.fr','0100000000','1 place de la Banque, 75000 Paris','1990-01-01','$2b$12$HqkLDPVZa3gjVPnZJ2aZKu6JAXRh2jHWrX317n0.a.wcrPfdU2/xi',1);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (2,'Martin','Alice','alice@exemple.fr','0611111111','12 rue de la Paix, 75002 Paris','1998-03-14','$2b$12$vzaPL.pW0j171JBnnEEPXu.zSGsaNERGDBj62rAD/Nb/xOel0M7Eq',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (3,'Bernard','Hugo','hugo@exemple.fr','0622222222','5 cours Lafayette, 69003 Lyon','1985-11-02','$2b$12$Z69tBzOLFA7UzvH/X5gmZ.8RYr.1JuXNSeaEFeM3byAOieoVKzc1a',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (4,'Petit','Inès','ines@exemple.fr','0633333333','8 quai des Chartrons, 33000 Bordeaux','2001-07-25','$2b$12$t4ZOE1eIog3QM8Vtm6.WpuScJ/UwCDEN1ZfYRLnafeZ7BCKH92RNe',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (5,'Moreau','Karim','karim@exemple.fr','0644444444','27 rue Nationale, 59800 Lille','1979-01-30','$2b$12$WMFfVMSr..WhUc9frTZgKO4kRnKiCioOyGdHc.YUfatYG4lRRwoxK',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (6,'Roux','Léa','lea@exemple.fr','0655555555','3 place du Capitole, 31000 Toulouse','1992-09-08','$2b$12$PjM/1LwuVsJ3NRKRzhaz/eAuzthv4s9jShTTvu1pDhQPSIolJn.NO',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (7,'Fournier','Tom','tom@exemple.fr','0666666666','41 boulevard Longchamp, 13001 Marseille','2003-05-19','$2b$12$JbIwLx7OKgTwSJQPeIArRuwRU/Rkx7cD1dfQg51HUIOfLSjFQ929S',0);

INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (1,2,'FR76-KPBK-9038-4918-0641-3285-923','COURANT',3795.10,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (2,2,'FR76-KPBK-3137-0543-6498-9373-542','LIVRET_A',400.00,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (3,2,'FR76-KPBK-4387-9713-5206-6956-048','PEL',0.00,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (4,3,'FR76-KPBK-5087-5117-4340-7571-006','COURANT',4844.90,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (5,3,'FR76-KPBK-8051-6715-2808-3091-475','PEL',600.00,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (6,4,'FR76-KPBK-0935-1031-3045-3927-388','COURANT',1406.00,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (7,4,'FR76-KPBK-5432-9118-0472-7704-282','LIVRET_A',150.00,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (8,5,'FR76-KPBK-2790-6993-4954-5907-642','COURANT',1824.25,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (9,5,'FR76-KPBK-6926-2964-4035-1278-767','LIVRET_A',300.00,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (10,6,'FR76-KPBK-3130-3465-4380-2055-510','COURANT',1731.05,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (11,6,'FR76-KPBK-2604-9407-9905-1125-190','PEL',250.00,'ACTIF','2026-09-01 09:15:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (12,7,'FR76-KPBK-8723-1292-8337-1729-425','COURANT',865.00,'BLOQUE','2026-09-01 09:15:00.000000');

INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (1,NULL,1,'DEPOT',2150.00,'Salaire septembre','2026-09-03 10:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (2,NULL,4,'DEPOT',3200.00,'Salaire septembre','2026-09-05 11:35:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (3,NULL,6,'DEPOT',780.50,'Bourse','2026-09-07 12:45:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (4,NULL,8,'DEPOT',2890.00,'Salaire septembre','2026-09-09 13:55:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (5,NULL,10,'DEPOT',1975.30,'Salaire septembre','2026-09-11 15:05:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (6,NULL,12,'DEPOT',450.00,'Job étudiant','2026-09-13 16:15:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (7,1,2,'VIREMENT_EMIS',400.00,'Épargne','2026-09-15 17:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (8,1,2,'VIREMENT_RECU',400.00,'Épargne','2026-09-15 17:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (9,4,5,'VIREMENT_EMIS',600.00,'Projet maison','2026-09-17 18:35:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (10,4,5,'VIREMENT_RECU',600.00,'Projet maison','2026-09-17 18:35:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (11,1,NULL,'RETRAIT',60.00,'Distributeur','2026-09-19 19:45:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (12,8,10,'VIREMENT_EMIS',125.75,'Cadeau commun','2026-09-21 20:55:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (13,8,10,'VIREMENT_RECU',125.75,'Cadeau commun','2026-09-21 20:55:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (14,6,NULL,'RETRAIT',40.00,'Distributeur','2026-09-23 22:05:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (15,10,11,'VIREMENT_EMIS',250.00,'Épargne','2026-09-25 23:15:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (16,10,11,'VIREMENT_RECU',250.00,'Épargne','2026-09-25 23:15:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (17,12,6,'VIREMENT_EMIS',35.00,'Courses','2026-09-28 00:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (18,12,6,'VIREMENT_RECU',35.00,'Courses','2026-09-28 00:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (19,4,NULL,'RETRAIT',1000.00,'Achat vélo','2026-09-30 01:35:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (20,8,9,'VIREMENT_EMIS',500.00,'Épargne','2026-10-02 02:45:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (21,8,9,'VIREMENT_RECU',500.00,'Épargne','2026-10-02 02:45:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (22,NULL,1,'DEPOT',2150.00,'Salaire octobre','2026-10-04 03:55:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (23,NULL,4,'DEPOT',3200.00,'Salaire octobre','2026-10-06 05:05:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (24,6,7,'VIREMENT_EMIS',150.00,'Épargne','2026-10-08 06:15:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (25,6,7,'VIREMENT_RECU',150.00,'Épargne','2026-10-08 06:15:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (26,1,4,'VIREMENT_EMIS',89.90,'Billets de train','2026-10-10 07:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (27,1,4,'VIREMENT_RECU',89.90,'Billets de train','2026-10-10 07:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (28,NULL,6,'DEPOT',780.50,'Bourse','2026-10-12 08:35:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (29,10,NULL,'RETRAIT',120.00,'Distributeur','2026-10-14 09:45:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (30,9,8,'VIREMENT_EMIS',200.00,'Réparation voiture','2026-10-16 10:55:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (31,9,8,'VIREMENT_RECU',200.00,'Réparation voiture','2026-10-16 10:55:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (32,8,NULL,'RETRAIT',640.00,'Garagiste','2026-10-18 12:05:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (33,NULL,12,'DEPOT',450.00,'Job étudiant','2026-10-20 13:15:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (34,4,1,'VIREMENT_EMIS',45.00,'Restaurant','2026-10-22 14:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (35,4,1,'VIREMENT_RECU',45.00,'Restaurant','2026-10-22 14:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (36,NULL,10,'DEPOT',1975.30,'Salaire septembre (saisi deux fois)','2026-10-24 15:35:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (37,10,NULL,'ANNULATION',1975.30,'Annulation de l\'opération n° 36','2026-10-24 15:35:00.000000',36);

