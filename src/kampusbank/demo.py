"""Données de démonstration : python -m kampusbank.demo

Remplit la persistance choisie dans kampusbank.toml (fichier JSON ou base MySQL).
Tout passe par les services : les données respectent donc toutes les règles de gestion.
"""

import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

from kampusbank.assemblage import Services, construire_services
from kampusbank.config.configuration import Configuration, charger_configuration
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.exceptions import KampusBankError, PersistanceError
from kampusbank.domaine.user import User

MOT_DE_PASSE = "Demo1234"  # le même pour tous les clients de démonstration
DEBUT = datetime(2026, 9, 1, 9, 15)
ENTRE_DEUX_OPERATIONS = timedelta(days=2, hours=1, minutes=10)

# (nom, prénom, email, téléphone, adresse, date de naissance)
CLIENTS: tuple[tuple[str, str, str, str, str, date], ...] = (
    ("Martin", "Alice", "alice@exemple.fr", "0611111111", "12 rue de la Paix, 75002 Paris",
     date(1998, 3, 14)),
    ("Bernard", "Hugo", "hugo@exemple.fr", "0622222222", "5 cours Lafayette, 69003 Lyon",
     date(1985, 11, 2)),
    ("Petit", "Inès", "ines@exemple.fr", "0633333333", "8 quai des Chartrons, 33000 Bordeaux",
     date(2001, 7, 25)),
    ("Moreau", "Karim", "karim@exemple.fr", "0644444444", "27 rue Nationale, 59800 Lille",
     date(1979, 1, 30)),
    ("Roux", "Léa", "lea@exemple.fr", "0655555555", "3 place du Capitole, 31000 Toulouse",
     date(1992, 9, 8)),
    ("Fournier", "Tom", "tom@exemple.fr", "0666666666", "41 boulevard Longchamp, 13001 Marseille",
     date(2003, 5, 19)),
)

# Nom du compte dans ce fichier -> (email du client, type de compte)
COMPTES: dict[str, tuple[str, str]] = {
    "alice": ("alice@exemple.fr", "COURANT"),
    "alice livret": ("alice@exemple.fr", "LIVRET_A"),
    "alice pel": ("alice@exemple.fr", "PEL"),  # reste vide : peut être supprimé (RG6)
    "hugo": ("hugo@exemple.fr", "COURANT"),
    "hugo pel": ("hugo@exemple.fr", "PEL"),
    "ines": ("ines@exemple.fr", "COURANT"),
    "ines livret": ("ines@exemple.fr", "LIVRET_A"),
    "karim": ("karim@exemple.fr", "COURANT"),
    "karim livret": ("karim@exemple.fr", "LIVRET_A"),
    "lea": ("lea@exemple.fr", "COURANT"),
    "lea pel": ("lea@exemple.fr", "PEL"),
    "tom": ("tom@exemple.fr", "COURANT"),  # bloqué à la fin (RG7)
}

# (compte débité ou "", compte crédité ou "", montant, libellé), dans l'ordre chronologique
OPERATIONS: tuple[tuple[str, str, str, str], ...] = (
    ("", "alice", "2150.00", "Salaire septembre"),
    ("", "hugo", "3200.00", "Salaire septembre"),
    ("", "ines", "780.50", "Bourse"),
    ("", "karim", "2890.00", "Salaire septembre"),
    ("", "lea", "1975.30", "Salaire septembre"),
    ("", "tom", "450.00", "Job étudiant"),
    ("alice", "alice livret", "400.00", "Épargne"),
    ("hugo", "hugo pel", "600.00", "Projet maison"),
    ("alice", "", "60.00", "Distributeur"),
    ("karim", "lea", "125.75", "Cadeau commun"),
    ("ines", "", "40.00", "Distributeur"),
    ("lea", "lea pel", "250.00", "Épargne"),
    ("tom", "ines", "35.00", "Courses"),
    ("hugo", "", "1000.00", "Achat vélo"),  # le plafond de retrait (RG9)
    ("karim", "karim livret", "500.00", "Épargne"),
    ("", "alice", "2150.00", "Salaire octobre"),
    ("", "hugo", "3200.00", "Salaire octobre"),
    ("ines", "ines livret", "150.00", "Épargne"),
    ("alice", "hugo", "89.90", "Billets de train"),
    ("", "ines", "780.50", "Bourse"),
    ("lea", "", "120.00", "Distributeur"),
    ("karim livret", "karim", "200.00", "Réparation voiture"),
    ("karim", "", "640.00", "Garagiste"),
    ("", "tom", "450.00", "Job étudiant"),
    ("hugo", "alice", "45.00", "Restaurant"),
)
DEPOT_EN_DOUBLE = ("", "lea", "1975.30", "Salaire septembre (saisi deux fois)")  # puis annulé


class HorlogeDemo:
    """Horloge injectée dans les services pour étaler les opérations sur plusieurs semaines."""

    def __init__(self, debut: datetime) -> None:
        self._maintenant = debut

    def __call__(self) -> datetime:
        """Renvoie le moment actuel de la démonstration."""
        return self._maintenant

    def avancer(self) -> None:
        """Passe au moment de l'opération suivante."""
        self._maintenant += ENTRE_DEUX_OPERATIONS


def remplir(config: Configuration) -> Services:
    """Crée clients, comptes et transactions ; refuse si la banque a déjà des clients."""
    horloge = HorlogeDemo(DEBUT)
    services = construire_services(config, horloge)
    admin = services.auth.connecter(config.admin_initial.email, config.admin_initial.mot_de_passe)
    if services.admin.lister_clients():
        raise PersistanceError(
            "La banque contient déjà des clients : videz-la avant de créer la démonstration"
        )

    clients = {infos[2]: services.auth.inscrire(*infos, MOT_DE_PASSE) for infos in CLIENTS}
    comptes: dict[str, CompteBancaire] = {}
    for nom, (email, type_compte) in COMPTES.items():
        services.session.ouvrir(clients[email])
        comptes[nom] = services.comptes.ouvrir_compte(type_compte)

    for operation in (*OPERATIONS, DEPOT_EN_DOUBLE):
        horloge.avancer()
        _executer(services, clients, comptes, operation)

    services.session.ouvrir(admin)
    services.admin.annuler_derniere_operation(comptes["lea"].id)  # RG13
    services.admin.bloquer_compte(comptes["tom"].id)  # RG7
    return services


def _executer(services: Services, clients: dict[str, User], comptes: dict[str, CompteBancaire],
              operation: tuple[str, str, str, str]) -> None:
    """Exécute un dépôt, un retrait ou un virement au nom du client concerné."""
    source, destinataire, texte, libelle = operation
    montant = Decimal(texte)
    services.session.ouvrir(clients[COMPTES[source or destinataire][0]])
    if not source:
        services.operations.deposer(comptes[destinataire].id, montant, libelle)
    elif not destinataire:
        services.operations.retirer(comptes[source].id, montant, libelle)
    else:
        services.operations.virer(comptes[source].id, comptes[destinataire].iban, montant, libelle)


def main() -> None:
    """Crée la démonstration et affiche les identifiants à utiliser."""
    try:
        config = charger_configuration()
        statistiques = remplir(config).admin.statistiques()
    except KampusBankError as e:
        print(f"Démonstration non créée : {e}", file=sys.stderr)
        sys.exit(1)
    print(f"Démonstration créée : {statistiques.nb_clients} clients, "
          f"{statistiques.nb_comptes} comptes.")
    print(f"Administrateur : {config.admin_initial.email} / {config.admin_initial.mot_de_passe}")
    print(f"Clients (mot de passe {MOT_DE_PASSE}) : {', '.join(c[2] for c in CLIENTS)}")


if __name__ == "__main__":
    main()
