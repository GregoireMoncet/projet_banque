from collections.abc import Callable
from datetime import date, datetime, timedelta

from kampusbank.domaine import validation
from kampusbank.domaine.exceptions import (
    CompteUtilisateurBloqueError,
    EmailDejaUtiliseError,
    IdentifiantsInvalidesError,
)
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot
from kampusbank.service import hachage
from kampusbank.service.session import Session


class AuthService:
    """Inscription, connexion et déconnexion des utilisateurs (RG1, RG3, RG14 à RG16)."""

    def __init__(
        self,
        depot: Depot,
        session: Session,
        max_echecs: int,
        duree_blocage: timedelta,
        horloge: Callable[[], datetime] = datetime.now,
    ) -> None:
        self._depot = depot
        self._session = session
        self._max_echecs = max_echecs
        self._duree_blocage = duree_blocage
        self._horloge = horloge
        self._echecs: dict[str, int] = {}  # email -> nombre d'échecs consécutifs
        self._bloque_jusqua: dict[str, datetime] = {}  # email -> fin du blocage

    def inscrire(
        self,
        nom: str,
        prenom: str,
        email: str,
        telephone: str,
        adresse: str,
        date_naissance: date,
        mot_de_passe: str,
    ) -> User:
        """Crée un compte client et le renvoie avec son identifiant.

        Lève une ValidationError si un champ est invalide (RG14 à RG16)
        et EmailDejaUtiliseError si l'email existe déjà (RG14).
        """
        return self._creer_utilisateur(
            nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe,
            admin=False,
        )

    def creer_admin_si_absent(
        self,
        nom: str,
        prenom: str,
        email: str,
        telephone: str,
        adresse: str,
        date_naissance: date,
        mot_de_passe: str,
    ) -> User:
        """Crée l'administrateur initial au premier lancement ; le renvoie s'il existe déjà."""
        existant = self._depot.trouver_user_par_email(self._normaliser_email(email))
        if existant is not None:
            return existant
        return self._creer_utilisateur(
            nom, prenom, email, telephone, adresse, date_naissance, mot_de_passe,
            admin=True,
        )

    def connecter(self, email: str, mot_de_passe: str) -> User:
        """Authentifie l'utilisateur et ouvre la session.

        Lève CompteUtilisateurBloqueError pendant un blocage (RG3)
        et IdentifiantsInvalidesError si l'email ou le mot de passe est faux.
        """
        email = self._normaliser_email(email)
        maintenant = self._horloge()

        # 1. Blocage en cours ? (vérifié AVANT le mot de passe)
        fin_blocage = self._bloque_jusqua.get(email)
        if fin_blocage is not None:
            if maintenant < fin_blocage:
                raise CompteUtilisateurBloqueError(
                    f"Compte bloqué jusqu'à {fin_blocage:%H:%M} "
                    "suite à trop d'échecs de connexion"
                )
            del self._bloque_jusqua[email]  # blocage expiré

        # 2. Vérification des identifiants
        utilisateur = self._depot.trouver_user_par_email(email)
        if utilisateur is None or not hachage.verifier(
            mot_de_passe, utilisateur.mot_de_passe_hash
        ):
            self._enregistrer_echec(email, maintenant)
            raise IdentifiantsInvalidesError()

        # 3. Succès : on remet les compteurs à zéro
        self._echecs.pop(email, None)
        self._session.ouvrir(utilisateur)
        return utilisateur

    def deconnecter(self) -> None:
        """Ferme la session courante."""
        self._session.fermer()

    def _creer_utilisateur(
        self,
        nom: str,
        prenom: str,
        email: str,
        telephone: str,
        adresse: str,
        date_naissance: date,
        mot_de_passe: str,
        admin: bool,
    ) -> User:
        """Valide, hache le mot de passe puis enregistre un nouvel utilisateur."""
        email = self._normaliser_email(email)

        # 1. Validation centralisée (EC5)
        validation.valider_obligatoire(nom, "Nom")
        validation.valider_obligatoire(prenom, "Prénom")
        validation.valider_obligatoire(adresse, "Adresse")
        validation.valider_email(email)
        validation.valider_telephone(telephone)
        validation.valider_date_naissance(date_naissance, self._horloge().date())
        validation.valider_mot_de_passe(mot_de_passe)

        # 2. Unicité de l'email (RG14)
        if self._depot.trouver_user_par_email(email) is not None:
            raise EmailDejaUtiliseError()

        # 3. Hachage du mot de passe (RG1) puis enregistrement
        utilisateur = User(  # id = 0 : le dépôt attribue le véritable identifiant
            nom=nom.strip(),
            prenom=prenom.strip(),
            email=email,
            telephone=telephone,
            adresse=adresse.strip(),
            date_naissance=date_naissance,
            mot_de_passe_hash=hachage.hacher(mot_de_passe),
            admin=admin,
        )
        return self._depot.ajouter_user(utilisateur)

    def _enregistrer_echec(self, email: str, maintenant: datetime) -> None:
        """Compte un échec et bloque le compte quand le seuil est atteint (RG3)."""
        nb_echecs = self._echecs.get(email, 0) + 1
        if nb_echecs >= self._max_echecs:
            self._bloque_jusqua[email] = maintenant + self._duree_blocage
            self._echecs.pop(email, None)
        else:
            self._echecs[email] = nb_echecs

    @staticmethod
    def _normaliser_email(email: str) -> str:
        """Évite que « Bob@x.fr » et « bob@x.fr » soient deux comptes différents."""
        return email.strip().lower()
