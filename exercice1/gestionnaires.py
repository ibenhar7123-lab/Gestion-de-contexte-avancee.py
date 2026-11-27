import logging
from contextlib import contextmanager, ExitStack
from pathlib import Path

log = logging.getLogger("exercice1")


# ---------- Partie 1 : __enter__ / __exit__ ----------
class TempFileWriter:
    def __init__(self, chemin="temp.txt", supprimer_exceptions=False):
        self.filepath = Path(chemin)
        self.supprimer_exceptions = supprimer_exceptions  # extension : reprise sur exception
        self.f = None

    def __enter__(self):
        self.f = self.filepath.open("w", encoding="utf-8")
        log.info("Ouverture de %s", self.filepath)
        return self.f

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            self.f.close()
        finally:
            self.filepath.unlink(missing_ok=True)   # supprimé même si close() échoue
            log.info("Fermeture et suppression de %s", self.filepath)
        # True => l'exception est avalée ; None/False => elle se propage
        return self.supprimer_exceptions and exc_type is not None


# ---------- Partie 2 : @contextmanager ----------
@contextmanager
def temp_file(chemin="temp.txt"):
    path = Path(chemin)
    f = path.open("w", encoding="utf-8")
    log.info("Ouverture de %s", path)
    try:
        yield f
    finally:
        f.close()
        path.unlink(missing_ok=True)
        log.info("Fermeture et suppression de %s", path)


# ---------- Partie 3 : ExitStack ----------
@contextmanager
def fichiers_multiples(chemins, mode="w"):
    """Ouvre plusieurs fichiers et les ferme TOUS, même si une ouverture ou le bloc échoue."""
    with ExitStack() as stack:
        yield [stack.enter_context(open(p, mode, encoding="utf-8")) for p in chemins]
