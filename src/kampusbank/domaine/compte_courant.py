from kampusbank.domaine.compte_bancaire import CompteBancaire


class CompteCourant(CompteBancaire):
    """Compte courant, pour les opérations du quotidien."""

    @classmethod
    def code(cls) -> str:
        """Code enregistré en base."""
        return "COURANT"

    @classmethod
    def libelle(cls) -> str:
        """Nom affiché."""
        return "Compte courant"
