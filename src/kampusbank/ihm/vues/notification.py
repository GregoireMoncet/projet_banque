import tkinter as tk

from kampusbank.ihm.vues import theme


class Notification(tk.Frame):
    """Message affiché en bas de la fenêtre ; disparaît seul ou au clic."""

    DUREE_MS = 4500
    DUREE_ERREUR_MS = 8000

    def __init__(self, parent: tk.Misc, message: str, erreur: bool = False) -> None:
        fond, texte = (theme.ENCRE, theme.PAPIER) if erreur else ("white", theme.ENCRE)
        super().__init__(parent, background=fond, highlightthickness=2,
                         highlightbackground=theme.ENCRE, padx="15p", pady="9p", cursor="hand2")
        etiquettes = (
            tk.Label(self, text="Erreur" if erreur else "C'est fait", font=theme.TITRE_CARTE,
                     background=fond, foreground=texte),
            tk.Label(self, text=message, font=theme.TEXTE, background=fond, foreground=texte,
                     justify="left", wraplength="330p"),
        )
        for widget in (self, *etiquettes):
            widget.bind("<Button-1>", lambda _e: self.destroy())
        for etiquette in etiquettes:
            etiquette.pack(anchor="w")
        self.place(relx=0.5, rely=0.97, anchor="s")
        self._minuterie = self.after(self.DUREE_ERREUR_MS if erreur else self.DUREE_MS,
                                     self.destroy)

    def destroy(self) -> None:
        """Annule la disparition automatique avant de retirer le message."""
        self.after_cancel(self._minuterie)
        super().destroy()
