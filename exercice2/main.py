import os
from contextlib import ExitStack
from datetime import datetime
from connexion import ConnectionManager

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "log.txt")

print("=== Partie 2 : tout se passe bien ===")
with ExitStack() as stack:
    log = stack.enter_context(open(LOG, "a", encoding="utf-8"))
    conn = stack.enter_context(ConnectionManager("Serveur X"))
    log.write(f"[{datetime.now()}] Tâche effectuée sur {conn.service_name}\n")
print("log fermé :", log.closed, "| connecté :", conn.connecte)

print("\n=== Partie 3 : erreur dans le bloc ===")
try:
    with ExitStack() as stack:
        log = stack.enter_context(open(LOG, "a", encoding="utf-8"))
        conn = stack.enter_context(ConnectionManager("Base Y"))
        raise RuntimeError("Erreur de traitement")
except RuntimeError as e:
    print("Exception remontée :", e)
print("log fermé :", log.closed, "| connecté :", conn.connecte)

print("\n=== Extension : plusieurs connexions ===")
with ExitStack() as stack:
    conns = [stack.enter_context(ConnectionManager(n)) for n in ("A", "B", "C")]
print("toutes déconnectées :", not any(c.connecte for c in conns))
