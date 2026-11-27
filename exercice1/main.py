import logging
import os
import tempfile
from gestionnaires import TempFileWriter, temp_file, fichiers_multiples

logging.basicConfig(level=logging.INFO, format="[LOG] %(message)s")

with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "temp.txt")

    print("--- Partie 1")
    with TempFileWriter(p) as f:
        f.write("Contenu temporaire\n")
        print("existe dans le bloc :", os.path.exists(p))
    print("existe après le bloc :", os.path.exists(p))

    print("--- Partie 2")
    with temp_file(p) as f:
        f.write("Autre test\n")
    print("existe après le bloc :", os.path.exists(p))

    print("--- Partie 3")
    chemins = [os.path.join(d, n) for n in ("a.txt", "b.txt", "c.txt")]
    with fichiers_multiples(chemins) as fichiers:
        for f in fichiers:
            f.write("test\n")
    print("fermés :", all(f.closed for f in fichiers))

    print("--- Erreur dans le bloc (fichier quand même supprimé)")
    try:
        with temp_file(p) as f:
            raise RuntimeError("boum")
    except RuntimeError as e:
        print("exception propagée :", e, "| existe :", os.path.exists(p))

    print("--- Reprise sur exception")
    with TempFileWriter(p, supprimer_exceptions=True):
        raise RuntimeError("avalée")
    print("le programme continue")
