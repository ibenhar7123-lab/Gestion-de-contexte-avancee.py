import os
from batch_processor import BatchProcessor, BatchError

BASE = os.path.dirname(os.path.abspath(__file__))
JOURNAL = os.path.join(BASE, "journal.log")


def lancer(nom, **options):
    print(f"\n=== {nom} {options or ''}")
    batch = BatchProcessor(os.path.join(BASE, "data", nom), JOURNAL, **options)
    try:
        with batch:
            batch.traiter()
        print(f"OK : {batch.traitees} ligne(s), {batch.erreurs} erreur(s)")
    except BatchError as e:
        print("Erreur de lot :", e)
    except Exception as e:
        print("Traitement interrompu :", type(e).__name__, "-", e)
    print("fichiers fermés :", batch._stack is None)


lancer("operations.csv")
lancer("operations_erreur.csv")                              # s'arrête à la ligne 2
lancer("operations_erreur.csv", arreter_sur_erreur=False)    # continue
lancer("absent.csv")
print("\nVoir le détail dans journal.log")
