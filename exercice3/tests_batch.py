import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from batch_processor import BatchProcessor, LectureError, EcritureError


class TestBatch(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.csv = self.chemin("ops.csv")
        self.journal = self.chemin("journal.log")

    def chemin(self, nom):
        return os.path.join(self._tmp.name, nom)

    def ecrire(self, contenu, chemin=None):
        with open(chemin or self.csv, "w", encoding="utf-8") as f:
            f.write(contenu)

    def lire_journal(self):
        with open(self.journal, encoding="utf-8") as f:
            return f.read()

    def lancer(self, **opts):
        with redirect_stdout(io.StringIO()):
            with BatchProcessor(self.csv, self.journal, **opts) as b:
                b.traiter()
        return b

    def test_nominal_et_journal(self):
        self.ecrire("afficher;a\n\nsomme;1;2\n")
        b = self.lancer()
        self.assertEqual((b.traitees, b.erreurs), (2, 0))
        j = self.lire_journal()
        self.assertIn("DÉBUT", j)
        self.assertIn("FIN du traitement : 2 ligne(s)", j)
        self.assertIn("Ligne 3 : fin OK", j)       # la ligne vide (2) est ignorée
        self.assertNotIn("Ligne 2", j)

    def test_fichiers_fermes_apres_with(self):
        self.ecrire("afficher;a\n")
        b = self.lancer()
        self.assertTrue(b._csv.closed and b._journal.closed)

    def test_exception_pendant_traitement(self):
        self.ecrire("afficher;a\ndiviser;1;0\nafficher;b\n")
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(ZeroDivisionError):
            with BatchProcessor(self.csv, self.journal) as b:
                b.traiter()
        self.assertTrue(b._csv.closed and b._journal.closed)
        j = self.lire_journal()
        self.assertIn("Ligne 2 : ERREUR ZeroDivisionError", j)
        self.assertIn("FIN ANORMALE", j)
        self.assertNotIn("Ligne 3", j)

    def test_continuer_sur_erreur(self):
        self.ecrire("afficher;a\ndiviser;1;0\nafficher;b\n")
        b = self.lancer(arreter_sur_erreur=False)
        self.assertEqual((b.traitees, b.erreurs), (2, 1))

    def test_operation_inconnue(self):
        self.ecrire("danser;x\n")
        with redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
            with BatchProcessor(self.csv, self.journal) as b:
                b.traiter()

    def test_csv_absent(self):
        with self.assertRaises(LectureError):
            with BatchProcessor(self.chemin("absent.csv"), self.journal):
                pass
        self.assertFalse(os.path.exists(self.journal))   # rien d'ouvert/créé

    def test_journal_impossible_ferme_le_csv(self):
        self.ecrire("afficher;a\n")
        b = BatchProcessor(self.csv, self.chemin("dossier_absent/j.log"))
        with self.assertRaises(EcritureError):
            b.__enter__()
        self.assertTrue(b._csv.closed)

    def test_erreur_de_lecture_encodage(self):
        with open(self.csv, "wb") as f:
            f.write(b"afficher;\xff\xfe\n")
        with redirect_stdout(io.StringIO()), self.assertRaises(LectureError):
            with BatchProcessor(self.csv, self.journal) as b:
                b.traiter()
        self.assertTrue(b._csv.closed)

    def test_traiter_hors_with(self):
        self.ecrire("afficher;a\n")
        with self.assertRaises(RuntimeError):
            BatchProcessor(self.csv, self.journal).traiter()

    def test_traitement_personnalise(self):
        self.ecrire("x;1\ny;2\n")
        vues = []
        self.lancer(traitement=vues.append)
        self.assertEqual(vues, [["x", "1"], ["y", "2"]])


if __name__ == "__main__":
    unittest.main()
