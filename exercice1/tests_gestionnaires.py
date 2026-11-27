import os
import tempfile
import unittest
from gestionnaires import TempFileWriter, temp_file, fichiers_multiples


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.p = os.path.join(self._tmp.name, "temp.txt")


class TestTempFileWriter(Base):
    def test_cree_puis_supprime(self):
        with TempFileWriter(self.p) as f:
            f.write("x")
            self.assertTrue(os.path.exists(self.p))
        self.assertFalse(os.path.exists(self.p))
        self.assertTrue(f.closed)

    def test_supprime_apres_exception_et_propage(self):
        with self.assertRaises(ValueError):
            with TempFileWriter(self.p):
                raise ValueError
        self.assertFalse(os.path.exists(self.p))

    def test_reprise_sur_exception(self):
        with TempFileWriter(self.p, supprimer_exceptions=True):
            raise ValueError
        self.assertFalse(os.path.exists(self.p))

    def test_fichier_deja_supprime_dans_le_bloc(self):
        with TempFileWriter(self.p) as f:
            f.close()
            os.remove(self.p)   # ne doit pas lever FileNotFoundError à la sortie


class TestTempFileGenerateur(Base):
    def test_cree_puis_supprime(self):
        with temp_file(self.p) as f:
            self.assertTrue(os.path.exists(self.p))
        self.assertFalse(os.path.exists(self.p))
        self.assertTrue(f.closed)

    def test_exception_propagee(self):
        with self.assertRaises(RuntimeError):
            with temp_file(self.p):
                raise RuntimeError
        self.assertFalse(os.path.exists(self.p))


class TestFichiersMultiples(Base):
    def chemins(self):
        return [os.path.join(self._tmp.name, n) for n in "abc"]

    def test_tous_ecrits_et_fermes(self):
        with fichiers_multiples(self.chemins()) as fs:
            for f in fs:
                f.write("test\n")
        self.assertTrue(all(f.closed for f in fs))
        for c in self.chemins():
            with open(c) as f:
                self.assertEqual(f.read(), "test\n")

    def test_fermeture_apres_exception(self):
        with self.assertRaises(RuntimeError):
            with fichiers_multiples(self.chemins()) as fs:
                raise RuntimeError
        self.assertTrue(all(f.closed for f in fs))

    def test_echec_ouverture_ferme_les_precedents(self):
        chemins = self.chemins()[:2] + [os.path.join(self._tmp.name, "nope", "c.txt")]
        with self.assertRaises(OSError):
            with fichiers_multiples(chemins):
                pass   # n'est jamais atteint


if __name__ == "__main__":
    unittest.main()
