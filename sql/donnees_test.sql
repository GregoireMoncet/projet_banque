-- Données de test de KampusBank, à charger après schema.sql dans une base vide :
--   mysql -u root -p -e "source sql/donnees_test.sql"   (ou phpMyAdmin, onglet Importer)
-- Contenu identique à « python -m kampusbank.demonstration » : 1 administrateur, 5 clients,
-- 11 comptes et 52 transactions.
-- Mots de passe (hachés ici avec bcrypt) : Admin1234 pour admin@kampusbank.fr,
-- Demo1234 pour tous les clients.

SET NAMES utf8mb4;
USE kampusbank;

INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (1,'Admin','KampusBank','admin@kampusbank.fr','0100000000','1 place de la Banque, 75000 Paris','1990-01-01','$2b$12$ZgUBUX.4KxsQrlP9KmEsy.RZjWU4afy2v2XtoyKxUfc1ig/Whu4Ni',1);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (2,'Moreau','Camille','camille.moreau@exemple.fr','0611223344','12 rue des Lilas, 75011 Paris','2004-03-12','$2b$12$UQ92bjcfLupjk2GKtvljn.sMtNnEkjLk9mfPK9XZpoUyqH7M/tWau',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (3,'Benali','Yanis','yanis.benali@exemple.fr','0622334455','5 avenue Jean Jaurès, 69007 Lyon','2003-11-02','$2b$12$/MnWc.cmZAWi58Ci6.F5duOykYLLH8NUKslhWcOgwYPPubRm4vW9i',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (4,'Petit','Louise','louise.petit@exemple.fr','0633445566','28 quai de la Fosse, 44000 Nantes','2005-06-25','$2b$12$/RXNE34lC2TfkikVuyP0C.EQbbA8qIEPS.9KeGLplHdZce1tV502C',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (5,'Nguyen','Minh','minh.nguyen@exemple.fr','0644556677','3 place du Capitole, 31000 Toulouse','2002-01-18','$2b$12$h5VGd.zos9JSO7K3f8Z8ROx95KzKvEV0m9PHsAFzRJ687kJhTeQ2G',0);
INSERT INTO users (id, nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe_hash, admin)
    VALUES (6,'Garcia','Inès','ines.garcia@exemple.fr','0655667788','41 rue Sainte, 13001 Marseille','2004-09-07','$2b$12$ZcWaoPeRiVSScP3NXMbyJOSwzbnyhXGennR8mudw9qR3oc9gt8NzS',0);

INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (1,2,'FR76-KPBK-1260-1184-3185-7560-506','COURANT',1275.20,'ACTIF','2026-09-06 10:41:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (2,2,'FR76-KPBK-1962-7343-3936-5540-059','LIVRET_A',300.00,'ACTIF','2026-09-07 04:04:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (3,3,'FR76-KPBK-2528-0076-4085-4520-523','COURANT',1643.20,'ACTIF','2026-09-07 21:27:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (4,3,'FR76-KPBK-6281-7668-5798-6751-517','PEL',600.00,'ACTIF','2026-09-08 14:50:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (5,4,'FR76-KPBK-6935-7060-7373-4025-979','COURANT',1070.00,'ACTIF','2026-09-09 08:13:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (6,4,'FR76-KPBK-0101-2796-5466-1871-864','LIVRET_A',100.00,'ACTIF','2026-09-10 01:36:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (7,5,'FR76-KPBK-1382-7888-4897-6438-125','COURANT',1878.50,'ACTIF','2026-09-10 18:59:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (8,5,'FR76-KPBK-1971-2079-5445-6760-284','PEL',800.00,'ACTIF','2026-09-11 12:22:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (9,6,'FR76-KPBK-6589-2061-1578-5827-646','COURANT',1460.50,'ACTIF','2026-09-12 05:45:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (10,6,'FR76-KPBK-2395-1359-2598-4996-434','LIVRET_A',240.00,'BLOQUE','2026-09-12 23:08:00.000000');
INSERT INTO comptes_bancaires (id, proprietaire_id, iban, type, solde, statut, date_creation)
    VALUES (11,2,'FR76-KPBK-7587-4303-7390-2693-551','PEL',0.00,'ACTIF','2026-09-13 16:31:00.000000');

INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (1,NULL,1,'DEPOT',850.00,'Revenu de septembre','2026-09-14 09:54:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (2,1,2,'VIREMENT_EMIS',150.00,'Épargne de septembre','2026-09-15 03:17:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (3,1,2,'VIREMENT_RECU',150.00,'Épargne de septembre','2026-09-15 03:17:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (4,1,NULL,'RETRAIT',62.40,'Courses','2026-09-15 20:40:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (5,NULL,3,'DEPOT',1240.50,'Revenu de septembre','2026-09-16 14:03:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (6,3,4,'VIREMENT_EMIS',300.00,'Épargne de septembre','2026-09-17 07:26:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (7,3,4,'VIREMENT_RECU',300.00,'Épargne de septembre','2026-09-17 07:26:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (8,3,NULL,'RETRAIT',118.90,'Courses','2026-09-18 00:49:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (9,NULL,5,'DEPOT',620.00,'Revenu de septembre','2026-09-18 18:12:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (10,5,6,'VIREMENT_EMIS',50.00,'Épargne de septembre','2026-09-19 11:35:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (11,5,6,'VIREMENT_RECU',50.00,'Épargne de septembre','2026-09-19 11:35:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (12,5,NULL,'RETRAIT',35.00,'Courses','2026-09-20 04:58:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (13,NULL,7,'DEPOT',1580.00,'Revenu de septembre','2026-09-20 22:21:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (14,7,8,'VIREMENT_EMIS',400.00,'Épargne de septembre','2026-09-21 15:44:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (15,7,8,'VIREMENT_RECU',400.00,'Épargne de septembre','2026-09-21 15:44:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (16,7,NULL,'RETRAIT',240.75,'Courses','2026-09-22 09:07:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (17,NULL,9,'DEPOT',930.25,'Revenu de septembre','2026-09-23 02:30:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (18,9,10,'VIREMENT_EMIS',120.00,'Épargne de septembre','2026-09-23 19:53:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (19,9,10,'VIREMENT_RECU',120.00,'Épargne de septembre','2026-09-23 19:53:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (20,9,NULL,'RETRAIT',80.00,'Courses','2026-09-24 13:16:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (21,NULL,1,'DEPOT',850.00,'Revenu de octobre','2026-09-25 06:39:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (22,1,2,'VIREMENT_EMIS',150.00,'Épargne de octobre','2026-09-26 00:02:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (23,1,2,'VIREMENT_RECU',150.00,'Épargne de octobre','2026-09-26 00:02:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (24,1,NULL,'RETRAIT',62.40,'Courses','2026-09-26 17:25:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (25,NULL,3,'DEPOT',1240.50,'Revenu de octobre','2026-09-27 10:48:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (26,3,4,'VIREMENT_EMIS',300.00,'Épargne de octobre','2026-09-28 04:11:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (27,3,4,'VIREMENT_RECU',300.00,'Épargne de octobre','2026-09-28 04:11:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (28,3,NULL,'RETRAIT',118.90,'Courses','2026-09-28 21:34:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (29,NULL,5,'DEPOT',620.00,'Revenu de octobre','2026-09-29 14:57:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (30,5,6,'VIREMENT_EMIS',50.00,'Épargne de octobre','2026-09-30 08:20:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (31,5,6,'VIREMENT_RECU',50.00,'Épargne de octobre','2026-09-30 08:20:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (32,5,NULL,'RETRAIT',35.00,'Courses','2026-10-01 01:43:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (33,NULL,7,'DEPOT',1580.00,'Revenu de octobre','2026-10-01 19:06:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (34,7,8,'VIREMENT_EMIS',400.00,'Épargne de octobre','2026-10-02 12:29:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (35,7,8,'VIREMENT_RECU',400.00,'Épargne de octobre','2026-10-02 12:29:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (36,7,NULL,'RETRAIT',240.75,'Courses','2026-10-03 05:52:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (37,NULL,9,'DEPOT',930.25,'Revenu de octobre','2026-10-03 23:15:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (38,9,10,'VIREMENT_EMIS',120.00,'Épargne de octobre','2026-10-04 16:38:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (39,9,10,'VIREMENT_RECU',120.00,'Épargne de octobre','2026-10-04 16:38:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (40,9,NULL,'RETRAIT',80.00,'Courses','2026-10-05 10:01:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (41,1,3,'VIREMENT_EMIS',25.00,'Remboursement','2026-10-06 03:24:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (42,1,3,'VIREMENT_RECU',25.00,'Remboursement','2026-10-06 03:24:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (43,3,5,'VIREMENT_EMIS',25.00,'Remboursement','2026-10-06 20:47:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (44,3,5,'VIREMENT_RECU',25.00,'Remboursement','2026-10-06 20:47:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (45,5,7,'VIREMENT_EMIS',25.00,'Remboursement','2026-10-07 14:10:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (46,5,7,'VIREMENT_RECU',25.00,'Remboursement','2026-10-07 14:10:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (47,7,9,'VIREMENT_EMIS',25.00,'Remboursement','2026-10-08 07:33:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (48,7,9,'VIREMENT_RECU',25.00,'Remboursement','2026-10-08 07:33:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (49,9,1,'VIREMENT_EMIS',25.00,'Remboursement','2026-10-09 00:56:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (50,9,1,'VIREMENT_RECU',25.00,'Remboursement','2026-10-09 00:56:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (51,NULL,7,'DEPOT',5000.00,'Erreur de saisie','2026-10-09 18:19:00.000000',NULL);
INSERT INTO transactions (id, compte_source_id, compte_destinataire_id, type, montant, libelle, date, transaction_annulee_id)
    VALUES (52,7,NULL,'ANNULATION',5000.00,'Annulation de l\'opération n° 51','2026-10-10 11:42:00.000000',51);
