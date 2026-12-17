from dataclasses import replace
from datetime import date

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.user import User
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service import hachage
from kampusbank.service.auth_service import AuthService
from kampusbank.service.session import Session
from tests.conftest import MOT_DE_PASSE, FausseHorloge


def inscrire(auth: AuthService, email: str = "bob@exemple.fr", telephone: str = "0698765432",
             mot_de_passe: str = MOT_DE_PASSE) -> User:
    return auth.inscrire("Martin", "Bob", email, telephone, "2 rue de Lyon",
                         date(1999, 1, 1), mot_de_passe)


# ---------- Inscription ----------

def test_inscription_attribue_un_id_et_enregistre(auth: AuthService, depot: DepotMemoire) -> None:
    user = inscrire(auth)
    assert user.id > 0
    assert depot.trouver_user_par_email("bob@exemple.fr") == user
    assert user.admin is False


def test_rg1_mot_de_passe_hache(client: User) -> None:
    assert client.mot_de_passe_hash != MOT_DE_PASSE
    assert hachage.verifier(MOT_DE_PASSE, client.mot_de_passe_hash)


def test_rg14_email_deja_utilise(auth: AuthService, client: User) -> None:
    with pytest.raises(exceptions.EmailDejaUtiliseError):
        inscrire(auth, email=client.email)


def test_rg14_email_unique_insensible_a_la_casse(auth: AuthService, client: User) -> None:
    with pytest.raises(exceptions.EmailDejaUtiliseError):
        inscrire(auth, email="  ALICE@Exemple.fr ")


def test_rg14_email_invalide_refuse(auth: AuthService) -> None:
    with pytest.raises(exceptions.EmailInvalideError):
        inscrire(auth, email="pas-un-email")


def test_rg15_telephone_invalide_refuse(auth: AuthService) -> None:
    with pytest.raises(exceptions.TelephoneInvalideError):
        inscrire(auth, telephone="06123")


def test_rg16_mot_de_passe_faible_refuse(auth: AuthService) -> None:
    with pytest.raises(exceptions.MotDePasseInvalideError):
        inscrire(auth, mot_de_passe="faible")


def test_champ_obligatoire_vide_refuse(auth: AuthService) -> None:
    with pytest.raises(exceptions.ChampObligatoireError):
        auth.inscrire("  ", "Bob", "bob@exemple.fr", "0698765432", "2 rue de Lyon",
                      date(1999, 1, 1), MOT_DE_PASSE)


def test_date_naissance_future_refusee(auth: AuthService) -> None:
    with pytest.raises(exceptions.DateInvalideError):
        auth.inscrire("Martin", "Bob", "bob@exemple.fr", "0698765432", "2 rue de Lyon",
                      date(2030, 1, 1), MOT_DE_PASSE)


# ---------- Administrateur initial ----------

def creer_admin(auth: AuthService) -> User:
    return auth.creer_admin_si_absent("Admin", "Kampus", "admin@kampusbank.fr", "0100000000",
                                      "1 place de la Banque", date(1990, 1, 1), "Admin1234")


def test_admin_initial_est_admin(auth: AuthService) -> None:
    admin = creer_admin(auth)
    assert admin.admin is True
    assert admin.mot_de_passe_hash != "Admin1234"


def test_admin_initial_pas_cree_deux_fois(auth: AuthService) -> None:
    assert creer_admin(auth) == creer_admin(auth)


# ---------- Connexion ----------

def test_connexion_reussie_ouvre_la_session(auth: AuthService, session: Session,
                                            client: User) -> None:
    user = auth.connecter(client.email, MOT_DE_PASSE)
    assert user == client
    assert session.utilisateur == client


def test_connexion_email_insensible_a_la_casse(auth: AuthService, client: User) -> None:
    assert auth.connecter("ALICE@exemple.fr", MOT_DE_PASSE) == client


def test_connexion_mot_de_passe_trop_long(auth: AuthService, client: User) -> None:
    """bcrypt refuse plus de 72 octets : c'est un mauvais mot de passe, pas un plantage."""
    with pytest.raises(exceptions.IdentifiantsInvalidesError):
        auth.connecter(client.email, "A1" * 50)


def test_connexion_mauvais_mot_de_passe(auth: AuthService, session: Session,
                                        client: User) -> None:
    with pytest.raises(exceptions.IdentifiantsInvalidesError):
        auth.connecter(client.email, "Mauvais123")
    assert session.utilisateur is None


def test_connexion_email_inconnu(auth: AuthService) -> None:
    with pytest.raises(exceptions.IdentifiantsInvalidesError):
        auth.connecter("inconnu@exemple.fr", MOT_DE_PASSE)


def test_deconnexion_ferme_la_session(auth: AuthService, session: Session, client: User) -> None:
    auth.connecter(client.email, MOT_DE_PASSE)
    auth.deconnecter()
    assert session.utilisateur is None


# ---------- RG3 : blocage après 5 échecs ----------

def echouer(auth: AuthService, email: str, fois: int) -> None:
    for _ in range(fois):
        with pytest.raises(exceptions.IdentifiantsInvalidesError):
            auth.connecter(email, "Mauvais123")


def test_rg3_bloque_apres_5_echecs_meme_avec_bon_mot_de_passe(auth: AuthService,
                                                              client: User) -> None:
    echouer(auth, client.email, 5)
    with pytest.raises(exceptions.CompteUtilisateurBloqueError):
        auth.connecter(client.email, MOT_DE_PASSE)


def test_rg3_4_echecs_ne_bloquent_pas(auth: AuthService, client: User) -> None:
    echouer(auth, client.email, 4)
    assert auth.connecter(client.email, MOT_DE_PASSE) == client


def test_rg3_encore_bloque_avant_15_minutes(auth: AuthService, client: User,
                                            horloge: FausseHorloge) -> None:
    echouer(auth, client.email, 5)
    horloge.avancer(14)
    with pytest.raises(exceptions.CompteUtilisateurBloqueError):
        auth.connecter(client.email, MOT_DE_PASSE)


def test_rg3_debloque_apres_15_minutes(auth: AuthService, client: User,
                                       horloge: FausseHorloge) -> None:
    echouer(auth, client.email, 5)
    horloge.avancer(15)
    assert auth.connecter(client.email, MOT_DE_PASSE) == client


def test_rg3_succes_remet_le_compteur_a_zero(auth: AuthService, client: User) -> None:
    echouer(auth, client.email, 4)
    auth.connecter(client.email, MOT_DE_PASSE)
    auth.deconnecter()
    echouer(auth, client.email, 4)  # 4 + 4 échecs, mais pas consécutifs
    assert auth.connecter(client.email, MOT_DE_PASSE) == client


# ---------- RG2 : contrôle d'accès ----------

def test_rg2_fonction_client_sans_connexion(session: Session) -> None:
    with pytest.raises(exceptions.NonConnecteError):
        session.exiger_connexion()


def test_rg2_fonction_admin_sans_connexion(session: Session) -> None:
    with pytest.raises(exceptions.NonConnecteError):
        session.exiger_admin()


def test_rg2_fonction_admin_refusee_a_un_client(auth: AuthService, session: Session,
                                               client: User) -> None:
    auth.connecter(client.email, MOT_DE_PASSE)
    assert session.exiger_connexion() == client
    with pytest.raises(exceptions.AccesRefuseError):
        session.exiger_admin()


def test_rg2_fonction_admin_autorisee_a_un_admin(session: Session, client: User) -> None:
    admin = replace(client, admin=True)
    session.ouvrir(admin)
    assert session.exiger_admin() == admin
