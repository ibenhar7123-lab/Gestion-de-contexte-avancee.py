from datetime import datetime


class ConnectionManager:
    def __init__(self, service_name, echec_connexion=False):
        self.service_name = service_name
        self.echec_connexion = echec_connexion   # pour simuler un serveur indisponible
        self.connecte = False

    def __enter__(self):
        if self.echec_connexion:
            raise ConnectionError(f"{self.service_name} injoignable")
        self.connecte = True
        print(f"[{datetime.now()}] Connexion à {self.service_name} établie.")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.connecte = False
        print(f"[{datetime.now()}] Déconnexion de {self.service_name}.")
        if exc_type:
            print(f"Erreur détectée : {exc_type.__name__} — {exc_value}")
        return False   # ne pas avaler l'exception
