import csv
from contextlib import ExitStack
from datetime import datetime


class BatchError(Exception):
    """Base des erreurs du traitement par lots."""


class LectureError(BatchError):
    pass


class EcritureError(BatchError):
    pass


def executer_operation(ligne):
    """Traitement simulé : première colonne = opération, suivantes = arguments."""
    operation, *args = ligne
    if operation == "afficher":
        print("   ", " ".join(args))
    elif operation == "majuscule":
        print("   ", " ".join(args).upper())
    elif operation == "somme":
        print("   ", sum(float(a) for a in args))
    elif operation == "diviser":
        a, b = float(args[0]), float(args[1])
        print("   ", a / b)
    else:
        raise ValueError(f"Opération inconnue : {operation}")


class BatchProcessor:
    def __init__(self, csv_path, journal_path="journal.log",
                 traitement=executer_operation, arreter_sur_erreur=True):
        self.csv_path = csv_path
        self.journal_path = journal_path
        self.traitement = traitement
        self.arreter_sur_erreur = arreter_sur_erreur
        self.traitees = 0
        self.erreurs = 0
        self._csv = None
        self._journal = None
        self._stack = None

    # ------------------------------------------------ contexte
    def __enter__(self):
        stack = ExitStack()
        try:
            try:
                self._csv = stack.enter_context(open(self.csv_path, newline="", encoding="utf-8"))
            except OSError as e:
                raise LectureError(f"Impossible d'ouvrir '{self.csv_path}' : {e}") from e
            try:
                self._journal = stack.enter_context(open(self.journal_path, "a", encoding="utf-8"))
            except OSError as e:
                raise EcritureError(f"Impossible d'ouvrir '{self.journal_path}' : {e}") from e
            self._stack = stack
            self._journaliser(f"DÉBUT du traitement de '{self.csv_path}'")
        except BaseException:
            stack.close()     # ferme ce qui a déjà été ouvert
            self._stack = None
            raise
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self._journaliser(f"FIN du traitement : {self.traitees} ligne(s), {self.erreurs} erreur(s)")
            else:
                self._journaliser(f"FIN ANORMALE : {exc_type.__name__} — {exc_val}")
        except EcritureError:
            pass    # on ne masque pas l'exception d'origine ; la fermeture a lieu ci-dessous
        finally:
            self._stack.close()
            self._stack = None
        return False

    # ------------------------------------------------ traitement
    def _journaliser(self, message):
        try:
            self._journal.write(f"[{datetime.now()}] {message}\n")
            self._journal.flush()
        except (OSError, ValueError) as e:     # ValueError : fichier déjà fermé
            raise EcritureError(f"Écriture du journal impossible : {e}") from e

    def _lignes(self):
        try:
            for ligne in csv.reader(self._csv, delimiter=";"):
                yield ligne
        except (csv.Error, UnicodeDecodeError, OSError) as e:
            raise LectureError(f"Erreur de lecture de '{self.csv_path}' : {e}") from e

    def traiter(self):
        if self._stack is None:
            raise RuntimeError("BatchProcessor doit être utilisé dans un bloc 'with'.")
        for numero, ligne in enumerate(self._lignes(), start=1):
            if not ligne or not any(c.strip() for c in ligne):
                continue    # lignes vides ignorées
            self._journaliser(f"Ligne {numero} : début {ligne}")
            try:
                self.traitement(ligne)
            except Exception as e:
                self.erreurs += 1
                self._journaliser(f"Ligne {numero} : ERREUR {type(e).__name__} — {e}")
                if self.arreter_sur_erreur:
                    raise
            else:
                self.traitees += 1
                self._journaliser(f"Ligne {numero} : fin OK")
        return self.traitees
