import io
import os
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from connexion import ConnectionManager


class TestConnectionManager(unittest.TestCase):
    def test_connexion_deconnexion(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            with ConnectionManager("S") as c:
                self.assertTrue(c.connecte)
        self.assertFalse(c.connecte)
        self.assertIn("Connexion à S établie", buf.getvalue())
        self.assertIn("Déconnexion de S", buf.getvalue())

    def test_erreur_tracee_et_propagee(self):
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(RuntimeError):
            with ConnectionManager("S") as c:
                raise RuntimeError("oups")
        self.assertFalse(c.connecte)
        self.assertIn("RuntimeError — oups", buf.getvalue())

    def test_exitstack_ferme_les_deux_ressources(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            with self.assertRaises(RuntimeError):
                with ExitStack() as stack:
                    log = stack.enter_context(open(os.path.join(d, "log.txt"), "a"))
                    conn = stack.enter_context(ConnectionManager("Base Y"))
                    raise RuntimeError("Erreur de traitement")
            self.assertTrue(log.closed)
            self.assertFalse(conn.connecte)

    def test_echec_connexion_ferme_le_log(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            with self.assertRaises(ConnectionError):
                with ExitStack() as stack:
                    log = stack.enter_context(open(os.path.join(d, "log.txt"), "a"))
                    stack.enter_context(ConnectionManager("Z", echec_connexion=True))
            self.assertTrue(log.closed)

    def test_ordre_lifo(self):
        buf = io.StringIO()
        with redirect_stdout(buf), ExitStack() as stack:
            for n in ("A", "B"):
                stack.enter_context(ConnectionManager(n))
        sortie = buf.getvalue()
        self.assertLess(sortie.index("Déconnexion de B"), sortie.index("Déconnexion de A"))


if __name__ == "__main__":
    unittest.main()
