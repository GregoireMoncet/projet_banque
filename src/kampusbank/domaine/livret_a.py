from kampusbank.domaine.compte_bancaire import CompteBancaire


class LivretA(CompteBancaire):
    """Livret A, compte d'épargne."""

    @classmethod
    def code(cls) -> str:
        """Code enregistré en base."""
        return "LIVRET_A"

    @classmethod
    def libelle(cls) -> str:
        """Nom affiché."""
        return "Livret A"
