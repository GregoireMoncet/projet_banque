"""Point d'entrée : python -m kampusbank"""

import sys

from kampusbank.assemblage import construire_application
from kampusbank.domaine.exceptions import KampusBankError


def main() -> None:
    """Lance l'application KampusBank."""
    try:
        application = construire_application()
    except KampusBankError as e:
        print(f"Impossible de démarrer KampusBank : {e}", file=sys.stderr)
        sys.exit(1)
    application.mainloop()


if __name__ == "__main__":
    main()
