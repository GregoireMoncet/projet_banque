from kampusbank.domaine import validation
from kampusbank.domaine.exceptions import KampusBankError
from kampusbank.ihm.controleurs.navigation import Navigateur, NavigateurAdmin
from kampusbank.service.auth_service import AuthService


class ControleurAuth:
    """Contrôleur de l'inscription, de la connexion et de la déconnexion (MVC, EC8).

    Reçoit les saisies des vues, appelle le service et choisit l'écran suivant.
    Aucune règle de gestion ici : elles sont dans les services et la validation.
    """

    def __init__(self, auth: AuthService, navigateur: Navigateur) -> None:
        self._auth = auth
        self._navigateur = navigateur

    def connecter(self, email: str, mot_de_passe: str) -> None:
        """Tente une connexion puis affiche l'espace selon le rôle, ou l'erreur."""
        try:
            utilisateur = self._auth.connecter(email, mot_de_passe)
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return
        if utilisateur.admin and isinstance(self._navigateur, NavigateurAdmin):
            self._navigateur.afficher_espace_admin()
        else:
            self._navigateur.afficher_espace_client()

    def inscrire(
        self,
        nom: str,
        prenom: str,
        email: str,
        telephone: str,
        adresse: str,
        date_naissance: str,
        mot_de_passe: str,
        confirmation: str,
    ) -> None:
        """Crée le compte à partir des saisies (texte brut) du formulaire."""
        if mot_de_passe != confirmation:
            self._navigateur.afficher_erreur("Les deux mots de passe ne correspondent pas")
            return
        try:
            self._auth.inscrire(
                nom=nom,
                prenom=prenom,
                email=email,
                telephone=telephone.strip(),
                adresse=adresse,
                date_naissance=validation.convertir_date(date_naissance),
                mot_de_passe=mot_de_passe,
            )
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return
        self._navigateur.afficher_info("Compte créé : vous pouvez maintenant vous connecter")
        self._navigateur.afficher_connexion()

    def deconnecter(self) -> None:
        """Ferme la session et revient à l'écran de connexion."""
        self._auth.deconnecter()
        self._navigateur.afficher_connexion()

    def aller_inscription(self) -> None:
        """Ouvre le formulaire d'inscription."""
        self._navigateur.afficher_inscription()

    def aller_connexion(self) -> None:
        """Revient à l'écran de connexion."""
        self._navigateur.afficher_connexion()
