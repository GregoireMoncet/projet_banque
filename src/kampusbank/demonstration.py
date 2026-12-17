"""Jeu de données de démonstration : python -m kampusbank.demonstration

Remplit la persistance choisie dans kampusbank.toml en passant par les vrais services :
les données respectent donc toutes les règles de gestion.
"""

import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

from kampusbank.assemblage import creer_depot
from kampusbank.config.configuration import (
    FICHIER_PAR_DEFAUT,
    Configuration,
    charger_configuration,
)
from kampusbank.domaine.exceptions import KampusBankError
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot
from kampusbank.service.admin_service import AdminService
from kampusbank.service.auth_service import AuthService
from kampusbank.service.compte_service import CompteService
from kampusbank.service.operation_service import OperationService
from kampusbank.service.session import Session

MOT_DE_PASSE = "Demo1234"
DEBUT = datetime(2026, 9, 1, 9, 0)

CLIENTS: tuple[tuple[str, str, str, str, date], ...] = (
    # (nom, prénom, téléphone, adresse, date de naissance)
    ("Moreau", "Camille", "0611223344", "12 rue des Lilas, 75011 Paris", date(2004, 3, 12)),
    ("Benali", "Yanis", "0622334455", "5 avenue Jean Jaurès, 69007 Lyon", date(2003, 11, 2)),
    ("Petit", "Louise", "0633445566", "28 quai de la Fosse, 44000 Nantes", date(2005, 6, 25)),
    ("Nguyen", "Minh", "0644556677", "3 place du Capitole, 31000 Toulouse", date(2002, 1, 18)),
    ("Garcia", "Inès", "0655667788", "41 rue Sainte, 13001 Marseille", date(2004, 9, 7)),
)
MENSUALITES: tuple[tuple[str, str, str], ...] = (
    # Pour chaque client : (salaire ou bourse, épargne, dépense)
    ("850.00", "150.00", "62.40"),
    ("1240.50", "300.00", "118.90"),
    ("620.00", "50.00", "35.00"),
    ("1580.00", "400.00", "240.75"),
    ("930.25", "120.00", "80.00"),
)


class ClientsDejaPresentsError(KampusBankError):
    """Le jeu de démonstration ne s'ajoute pas à des données existantes."""

    def __init__(self) -> None:
        super().__init__("Des clients existent déjà : rien n'a été modifié")


class _Calendrier:
    """Horloge qui avance de quelques heures à chaque lecture, pour étaler les dates."""

    def __init__(self, debut: datetime) -> None:
        self._instant = debut

    def __call__(self) -> datetime:
        self._instant += timedelta(hours=17, minutes=23)
        return self._instant


def remplir(depot: Depot, config: Configuration) -> None:
    """Crée 1 administrateur, 5 clients, 11 comptes et plus de 30 transactions."""
    if any(not u.admin for u in depot.lister_users()):
        raise ClientsDejaPresentsError()
    horloge = _Calendrier(DEBUT)
    session = Session()
    auth = AuthService(depot, session, config.max_echecs_connexion, config.duree_blocage, horloge)
    comptes = CompteService(depot, session, horloge)
    operations = OperationService(depot, session, config.montant_minimum, config.plafond_retrait,
                                  horloge)
    a = config.admin_initial
    admin = auth.creer_admin_si_absent(a.nom, a.prenom, a.email, a.telephone, a.adresse,
                                       a.date_naissance, a.mot_de_passe)

    clients: list[User] = []
    for nom, prenom, telephone, adresse, naissance in CLIENTS:
        email = f"{prenom}.{nom}@exemple.fr".lower().replace("è", "e")
        clients.append(auth.inscrire(nom, prenom, email, telephone, adresse, naissance,
                                     MOT_DE_PASSE))

    courants = []
    epargnes = []
    for numero, client in enumerate(clients):
        session.ouvrir(client)
        courants.append(comptes.ouvrir_compte("COURANT"))
        epargnes.append(comptes.ouvrir_compte("PEL" if numero % 2 else "LIVRET_A"))
    session.ouvrir(clients[0])
    comptes.ouvrir_compte("PEL")  # un compte vide, que l'on peut supprimer (RG6)

    for mois in ("septembre", "octobre"):
        for client, courant, epargne, montants in zip(clients, courants, epargnes, MENSUALITES,
                                                      strict=True):
            revenu, economie, depense = map(Decimal, montants)
            session.ouvrir(client)
            operations.deposer(courant.id, revenu, f"Revenu de {mois}")
            operations.virer(courant.id, epargne.iban, economie, f"Épargne de {mois}")
            operations.retirer(courant.id, depense, "Courses")

    # Chacun rembourse le suivant : des virements entre clients, par IBAN
    for numero, client in enumerate(clients):
        session.ouvrir(client)
        suivant = courants[(numero + 1) % len(courants)]
        operations.virer(courants[numero].id, suivant.iban, Decimal("25.00"), "Remboursement")

    session.ouvrir(clients[3])
    operations.deposer(courants[3].id, Decimal("5000.00"), "Erreur de saisie")
    session.ouvrir(admin)
    service_admin = AdminService(depot, session, horloge)
    service_admin.annuler_derniere_operation(courants[3].id)  # RG13
    service_admin.bloquer_compte(epargnes[4].id)  # RG7


def main() -> None:
    """Remplit la persistance configurée et affiche comment se connecter."""
    try:
        config = charger_configuration(FICHIER_PAR_DEFAUT)
        depot = creer_depot(config)
        remplir(depot, config)
    except KampusBankError as e:
        print(f"Données de démonstration non créées : {e}", file=sys.stderr)
        sys.exit(1)
    print(f"Créés : {len(depot.lister_users())} utilisateurs, {len(depot.lister_comptes())} "
          f"comptes, {len(depot.lister_transactions())} transactions.")
    print(f"Mot de passe de tous les clients : {MOT_DE_PASSE}")
    for user in depot.lister_users():
        print(f"  {'admin ' if user.admin else 'client'}  {user.email}")


if __name__ == "__main__":
    main()
