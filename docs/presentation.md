# Préparation de la présentation

## Avant de commencer

```powershell
Remove-Item data\kampusbank.json -ErrorAction SilentlyContinue    # repartir de zéro
python -m kampusbank.demonstration
python -m kampusbank
```

Mots de passe : `Demo1234` pour les clients, `Admin1234` pour `admin@kampusbank.fr`.

## Démonstration (environ 8 minutes)

| Étape | À faire | À montrer |
|---|---|---|
| 1 | Se connecter en `camille.moreau@exemple.fr` avec un mauvais mot de passe, puis le bon | message d'erreur, connexion (RG3) |
| 2 | Page Comptes : supprimer le compte courant, puis le PEL | refusé, puis accepté (RG6) |
| 3 | Ouvrir un Livret A | IBAN généré (RG4), plusieurs comptes (RG5) |
| 4 | Opérations : retirer 1 500 € | plafond (RG9) |
| 5 | Virer 50 € du compte courant vers le Livret A | deux soldes modifiés (RG10, RG11) |
| 6 | Historique : filtrer par compte et par type | RG12 |
| 7 | Se déconnecter, se connecter en administrateur | espace différent selon le rôle (RG2) |
| 8 | Clients : chercher le nom « mi » (2 résultats), puis ajouter l'email « minh » | critères combinés |
| 9 | Comptes : annuler la dernière opération du compte courant de Camille | les deux soldes reviennent (RG13) |
| 10 | Bloquer un compte, regarder les statistiques | RG7 |
| 11 | Fermer, relancer | les données sont toujours là (EC6) |
| 12 | `python -m pytest` | tous les tests passent (EC9) |

## Questions probables

**Pourquoi `Decimal` et pas `float` ?** En virgule flottante, `0.1 + 0.2` ne vaut pas `0.3`. Avec de
l'argent, ces erreurs s'additionnent.

**Comment ajouter un type de compte ?** Une sous-classe de `CompteBancaire` avec `code()` et
`libelle()`, puis une entrée dans `TYPES_COMPTE` (`domaine/fabrique_comptes.py`). Rien d'autre à
changer.

**Que se passe-t-il si le programme s'arrête au milieu d'un virement ?** Rien n'est perdu. Les deux
comptes et les deux transactions sont écrits dans un fichier temporaire, qui remplace l'ancien d'un
coup (`DepotJson._ecrire`). Voir `OperationService._executer_virement`.

**Pourquoi une classe abstraite `Depot` ?** Les services ne savent pas où vont les données. Passer du
JSON à MySQL se fait dans `kampusbank.toml`.

**Comment fonctionne bcrypt ?** Il calcule une empreinte volontairement lente, avec un sel différent
à chaque fois : deux mots de passe identiques ont des empreintes différentes. On ne peut pas
retrouver le mot de passe, seulement vérifier une saisie (`service/hachage.py`).

**Où est vérifié le droit d'accès ?** Dans les services, au début de chaque méthode :
`Session.exiger_connexion` ou `exiger_admin`. De plus, `compte_du_client` (`service/acces.py`)
vérifie que le compte appartient bien au client.

**Comment tester le blocage de 15 minutes sans attendre ?** L'horloge est injectée dans le service.
Les tests en utilisent une fausse, qu'ils avancent (`FausseHorloge` dans `tests/conftest.py`).

**Comment tester les contrôleurs sans fenêtre ?** Ils parlent à un `Navigateur`. Les tests lui
substituent un faux, qui note les messages (`FauxNavigateur`).

**Pourquoi l'historique n'a-t-il pas de clé étrangère vers les comptes dans MySQL ?** Parce qu'il
doit rester après la suppression d'un compte.

**Quelle est la limite du blocage après 5 échecs ?** Il est gardé en mémoire : relancer l'application
le remet à zéro.

## À savoir expliquer chacun

Chaque membre doit pouvoir expliquer tout le code. Pour s'entraîner, chacun explique à l'autre la
partie qu'il n'a pas écrite, en suivant un clic du début à la fin :

1. une connexion : `VueConnexion` → `ControleurAuth` → `AuthService` → `Depot` ;
2. un virement : `VueOperations` → `ControleurOperation` → `OperationService` → `Depot` ;
3. une annulation : `VueAdmin` → `ControleurAdmin` → `AdminService.annuler_derniere_operation` ;
4. le démarrage : `__main__.py` → `assemblage.py` → `configuration.py`.
