from kampusbank.domaine.compte_bancaire import CompteBancaire


class PEL(CompteBancaire):
    """Plan Épargne Logement."""

    @classmethod
    def code(cls) -> str:
        """Code enregistré en base."""
        return "PEL"

    @classmethod
    def libelle(cls) -> str:
        """Nom affiché."""
        return "Plan Épargne Logement"
