"""Parcours de la vraie fenêtre : saisies, clics et navigation, avec les vrais services."""

import tkinter as tk
from collections.abc import Iterator
from dataclasses import replace
from datetime import date
from decimal import Decimal
from pathlib import Path
from tkinter import ttk
from types import TracebackType

import pytest

from kampusbank.assemblage import Services, construire_controleurs, construire_services
from kampusbank.config.configuration import charger_configuration
from kampusbank.ihm.application import Application
from kampusbank.ihm.vues.notification import Notification
from tests.conftest import MOT_DE_PASSE

CONFIG = charger_configuration(Path(__file__).parent.parent / "kampusbank.toml")


@pytest.fixture
def services() -> Services:
    """Vrais services, toujours en mémoire : aucun fichier de données n'est touché."""
    return construire_services(replace(CONFIG, type_persistance="memoire"))


def ouvrir_application(essais: int = 5) -> Application:
    """Ouvre la fenêtre ; le test est sauté seulement s'il n'y a pas d'écran.

    Sous Windows, Tk échoue parfois au hasard quand on ouvre beaucoup de fenêtres
    à la suite dans le même programme : il suffit de réessayer.
    """
    for _ in range(essais - 1):
        try:
            return Application()
        except tk.TclError:
            continue
    try:
        return Application()
    except tk.TclError as e:
        pytest.skip(f"pas d'affichage graphique : {e}")


@pytest.fixture
def fenetre(services: Services) -> Iterator[Application]:
    """Application ouverte sur l'écran de connexion ; toute erreur Tkinter fait échouer."""
    application = ouvrir_application()
    erreurs: list[BaseException] = []

    def noter(_type: type[BaseException], erreur: BaseException,
              _trace: TracebackType | None) -> None:
        erreurs.append(erreur)

    application.report_callback_exception = noter
    application.brancher(construire_controleurs(services, application))
    application.afficher_connexion()
    application.update()
    yield application
    application.destroy()
    assert erreurs == []


def descendants(widget: tk.Misc) -> Iterator[tk.Misc]:
    for enfant in widget.winfo_children():
        yield enfant
        yield from descendants(enfant)


def cliquer(fenetre: Application, texte: str) -> None:
    """Clique sur le bouton visible qui porte ce texte."""
    (bouton,) = [w for w in descendants(fenetre) if isinstance(w, ttk.Button)
                 and w.winfo_viewable() and w.cget("text") == texte]
    bouton.invoke()
    fenetre.update()


def remplir(fenetre: Application, *valeurs: str) -> None:
    """Remplit les zones de saisie visibles, dans l'ordre (hors listes déroulantes)."""
    champs = [w for w in descendants(fenetre)
              if w.winfo_class() == "TEntry" and w.winfo_viewable()]
    for champ, valeur in zip(champs, valeurs, strict=False):
        assert isinstance(champ, ttk.Entry)
        champ.delete(0, "end")
        champ.insert(0, valeur)


def message(fenetre: Application) -> str:
    """Texte de la notification affichée."""
    (notification,) = [w for w in fenetre.winfo_children() if isinstance(w, Notification)]
    return " ".join(str(w.cget("text")) for w in notification.winfo_children())


def test_inscription_puis_operations(fenetre: Application, services: Services) -> None:
    cliquer(fenetre, "Créer un compte")
    remplir(fenetre, "Durand", "Chloé", "chloe@exemple.fr", "0612345678", "3 rue de Nice",
            "17/05/2000", MOT_DE_PASSE, MOT_DE_PASSE)
    cliquer(fenetre, "S'inscrire")
    assert "Compte créé" in message(fenetre)

    remplir(fenetre, "chloe@exemple.fr", MOT_DE_PASSE)
    cliquer(fenetre, "Se connecter")
    cliquer(fenetre, "Ouvrir")
    cliquer(fenetre, "Opérations")
    remplir(fenetre, "150,50", "Bourse")
    cliquer(fenetre, "Déposer")
    assert message(fenetre) == "Confirmation Dépôt de 150,50 € effectué"
    (compte,) = services.comptes.mes_comptes()
    assert str(compte.solde) == "150.50"

    for page in ("Historique", "Profil", "Comptes"):
        cliquer(fenetre, page)
    cliquer(fenetre, "Copier l'IBAN")
    assert fenetre.clipboard_get() == compte.iban
    cliquer(fenetre, "Se déconnecter")
    assert services.session.utilisateur is None


def test_erreur_de_connexion_affichee(fenetre: Application) -> None:
    remplir(fenetre, "inconnu@exemple.fr", "Mauvais123")
    cliquer(fenetre, "Se connecter")
    assert message(fenetre) == "Erreur Identifiants invalides"


def test_parcours_administrateur(fenetre: Application, services: Services,
                                 monkeypatch: pytest.MonkeyPatch) -> None:
    services.auth.inscrire("Martin", "Bob", "bob@exemple.fr", "0698765432", "2 rue de Lyon",
                           date(1999, 1, 1), MOT_DE_PASSE)
    services.auth.connecter("bob@exemple.fr", MOT_DE_PASSE)
    compte = services.comptes.ouvrir_compte("COURANT")
    services.operations.deposer(compte.id, Decimal("80.00"), "Erreur de saisie")
    services.auth.deconnecter()

    remplir(fenetre, CONFIG.admin_initial.email, CONFIG.admin_initial.mot_de_passe)
    cliquer(fenetre, "Se connecter")
    remplir(fenetre, "mart", "bob@", "", "Martinez")  # 3 critères, puis le nom de la fiche
    cliquer(fenetre, "Rechercher")
    remplir(fenetre, "mart", "bob@", "", "Martinez")
    cliquer(fenetre, "Enregistrer")
    assert "Client mis à jour" in message(fenetre)
    assert [c.nom for c in services.admin.lister_clients()] == ["Martinez"]

    monkeypatch.setattr(fenetre, "confirmer", lambda _question: True)
    cliquer(fenetre, "Comptes")
    cliquer(fenetre, "Annuler la dernière opération")
    assert services.admin.lister_comptes()[0].solde == Decimal("0.00")
    cliquer(fenetre, "Bloquer")
    assert not services.admin.lister_comptes()[0].est_actif
    cliquer(fenetre, "Débloquer")
    assert services.admin.lister_comptes()[0].est_actif
    cliquer(fenetre, "Statistiques")

    cliquer(fenetre, "Clients")
    cliquer(fenetre, "Supprimer")
    assert services.admin.lister_clients() == []
