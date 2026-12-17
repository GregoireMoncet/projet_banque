"""Thème visuel : couleurs, polices et styles ttk partagés par toutes les vues."""

import ctypes
import sys
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont
from tkinter import ttk

PAPIER = "#eef2f7"
PAPIER_FONCE = "#dde5ef"
CARTE = "#ffffff"
ENCRE = "#0b1f3f"  # bleu nuit : textes, en-tête, carte bancaire
ENCRE_CLAIRE = "#1b3763"
ACCENT = "#1b55c0"  # actions principales
ACCENT_FONCE = "#153f90"
SELECTION = "#dbe7fb"
OR = "#d9b76c"
SUCCES = "#13734a"
ERREUR = "#b3261e"
GRIS = "#566580"
GRIS_CLAIR = "#afbed6"
FILET = "#cbd5e3"
RELIEF_CLAIR = "#d0dae7"
RELIEF_SOMBRE = "#1c3761"

# Polices nommées, utilisables dans n'importe quel widget
TEXTE = "KampusTexte"
TEXTE_GRAS = "KampusTexteGras"
CODE = "KampusCode"
CHIFFRE = "KampusChiffre"
TITRE_CARTE = "KampusTitreCarte"
TITRE = "KampusTitre"
LOGO_SERIF = "KampusLogoSerif"
LOGO_SANS = "KampusLogoSans"
GEANT_SERIF = "KampusGeantSerif"
GEANT_SANS = "KampusGeantSans"

_DOSSIER_POLICES = Path(__file__).parent.parent / "polices"


def activer_haute_resolution() -> None:
    """Windows : affichage net sur les écrans agrandis (à appeler avant la fenêtre)."""
    if sys.platform == "win32":
        ctypes.windll.shcore.SetProcessDpiAwareness(1)


def echelle(widget: tk.Misc) -> float:
    """Nombre de pixels réels pour un pixel à 96 points par pouce."""
    return float(widget.winfo_fpixels("1i")) / 96


def installer(racine: tk.Tk) -> list[tkfont.Font]:
    """Prépare polices et styles ; l'appelant garde la liste, sinon Tk oublie les polices."""
    _charger_polices()
    polices = _creer_polices(racine)
    _configurer_styles(racine)
    return polices


def _charger_polices() -> None:
    """Rend les polices du projet visibles par ce seul programme (Windows).

    Ailleurs, ou en cas d'échec, les polices de repli sont utilisées.
    """
    if sys.platform == "win32":
        prive = 0x10  # FR_PRIVATE : rien n'est installé sur la machine
        for fichier in _DOSSIER_POLICES.glob("*.ttf"):
            ctypes.windll.gdi32.AddFontResourceExW(str(fichier), prive, 0)


def _creer_polices(racine: tk.Tk) -> list[tkfont.Font]:
    disponibles = set(tkfont.families(racine))

    def famille(voulue: str, repli: str) -> str:
        return voulue if voulue in disponibles else repli

    serif = famille("Instrument Serif", "Georgia")
    sans = famille("Mona Sans", "Segoe UI")
    code = famille("Courier Prime", "Courier New")
    definitions: tuple[tuple[str, str, int, bool, bool], ...] = (
        # (nom, famille, taille, gras, italique)
        (TEXTE, sans, 10, False, False),
        (TEXTE_GRAS, sans, 10, True, False),
        (CODE, code, 10, False, False),
        (CHIFFRE, sans, 23, True, False),
        (TITRE_CARTE, serif, 17, False, False),
        (TITRE, serif, 34, False, False),
        (LOGO_SERIF, serif, 19, False, True),
        (LOGO_SANS, sans, 14, True, False),
        (GEANT_SERIF, serif, 76, False, True),
        (GEANT_SANS, sans, 58, True, False),
    )
    return [
        tkfont.Font(racine, name=nom, family=fam, size=taille,
                    weight="bold" if gras else "normal",
                    slant="italic" if italique else "roman")
        for nom, fam, taille, gras, italique in definitions
    ]


def _configurer_styles(racine: tk.Tk) -> None:
    style = ttk.Style(racine)
    style.theme_use("clam")
    style.configure(".", background=CARTE, foreground=ENCRE, font=TEXTE, bordercolor=FILET,
                    lightcolor=CARTE, darkcolor=CARTE, troughcolor=PAPIER_FONCE,
                    focuscolor=GRIS, insertcolor=ENCRE)

    style.configure("Carte.TFrame", relief="solid", borderwidth=1, bordercolor=FILET)
    style.configure("Titre.TLabel", font=TITRE_CARTE)
    style.configure("Discret.TLabel", foreground=GRIS)
    style.configure("Chiffre.TLabel", font=CHIFFRE)

    _style_bouton(style, "TButton", fond=ACCENT, texte=CARTE, survol=ACCENT_FONCE,
                  texte_survol=CARTE, bord=ACCENT)
    _style_bouton(style, "Secondaire.TButton", fond=CARTE, texte=ACCENT, survol=SELECTION,
                  texte_survol=ACCENT_FONCE, bord=ACCENT)
    _style_bouton(style, "Menu.TButton", fond=ENCRE, texte=GRIS_CLAIR, survol=ENCRE_CLAIRE,
                  texte_survol=PAPIER, bord=ENCRE)
    _style_bouton(style, "MenuActif.TButton", fond=PAPIER, texte=ENCRE, survol=PAPIER,
                  texte_survol=ENCRE, bord=PAPIER)

    for champ in ("TEntry", "TCombobox"):
        style.configure(champ, fieldbackground="white", background="white", padding="5p",
                        lightcolor="white", darkcolor="white", arrowcolor=ENCRE,
                        selectbackground=ENCRE, selectforeground=PAPIER)
        style.map(champ, bordercolor=[("focus", ACCENT)], lightcolor=[("focus", "white")],
                  fieldbackground=[("readonly", "white")], background=[("active", PAPIER_FONCE)],
                  selectbackground=[("readonly", "white")],
                  selectforeground=[("readonly", ENCRE)])
    for classe in ("TEntry", "TCombobox", "TCombobox*Listbox"):
        racine.option_add(f"*{classe}.font", TEXTE)
    racine.option_add("*TCombobox*Listbox.background", "white")
    racine.option_add("*TCombobox*Listbox.foreground", ENCRE)
    racine.option_add("*TCombobox*Listbox.selectBackground", ENCRE)
    racine.option_add("*TCombobox*Listbox.selectForeground", PAPIER)

    style.configure("Treeview", background=CARTE, fieldbackground=CARTE, borderwidth=0,
                    rowheight=round(32 * echelle(racine)))
    style.map("Treeview", background=[("selected", SELECTION)], foreground=[("selected", ENCRE)])
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    style.configure("Treeview.Heading", background=CARTE, foreground=GRIS, font=TEXTE,
                    relief="flat", padding="1p 4p")
    style.map("Treeview.Heading", background=[("active", CARTE)])

    style.configure("Vertical.TScrollbar", background=FILET, troughcolor=CARTE,
                    bordercolor=CARTE, lightcolor=FILET, darkcolor=FILET, arrowcolor=GRIS,
                    relief="flat")
    style.map("Vertical.TScrollbar", background=[("disabled", CARTE), ("active", GRIS_CLAIR)],
              lightcolor=[("disabled", CARTE)], darkcolor=[("disabled", CARTE)],
              arrowcolor=[("disabled", CARTE)])


def _style_bouton(style: ttk.Style, nom: str, *, fond: str, texte: str, survol: str,
                  texte_survol: str, bord: str) -> None:
    style.configure(nom, background=fond, foreground=texte, font=TEXTE_GRAS, bordercolor=bord,
                    lightcolor=fond, darkcolor=fond, relief="solid", padding="12p 6p",
                    anchor="center")
    style.map(nom, background=[("active", survol)], foreground=[("active", texte_survol)],
              lightcolor=[("active", survol)], darkcolor=[("active", survol)],
              relief=[("pressed", "solid")])
