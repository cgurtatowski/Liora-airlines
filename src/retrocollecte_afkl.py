import os
import json
import time
from datetime import date, timedelta, datetime

import requests
from dotenv import load_dotenv

# ---------------------------------------------------------
# 1. Réglages (à modifier ici, nulle part ailleurs)
# ---------------------------------------------------------
load_dotenv()
CLE = os.getenv("AFKL_API_KEY")
URL = "https://api.airfranceklm.com/opendata/flightstatus"
ENTETES = {"API-Key": CLE, "Accept": "application/hal+json"}

AEROPORT = "LYS"
DATE_DEBUT = date(2026, 5, 24)
DATE_FIN = date(2026, 11, 19)
MAX_APPELS = 60


# ---------------------------------------------------------
# 2. La fonction qui collecte UN jour
# ---------------------------------------------------------
def collecter_jour(jour):
    parametres = {
        "startRange": f"{jour}T00:00:00Z",
        "endRange": f"{jour}T23:59:59Z",
        "origin": AEROPORT,
        "pageSize": 100,
    }
    reponse = requests.get(URL, headers=ENTETES, params=parametres)
    code = reponse.status_code
    nb_vols = 0

    if code == 200:
        donnees = reponse.json()
        nb_vols = donnees["page"]["fullCount"]

        if donnees["page"]["totalPages"] > 1:
            print("ATTENTION : plusieurs pages, des vols manquent")

        nom_fichier = f"data/afkl_{AEROPORT}_{jour}.json"
        with open(nom_fichier, "w", encoding="utf-8") as fichier:
            json.dump(donnees, fichier, ensure_ascii=False, indent=2)

    # Dans tous les cas, on ajoute une ligne au journal
    # ("a" = ajouter à la fin, sans effacer ce qui existe)
    maintenant = datetime.now()
    ligne = f"{maintenant} | {jour} | code {code} | {nb_vols} vols\n"
    with open("data/journal_collecte.txt", "a", encoding="utf-8") as journal:
        journal.write(ligne)

    print(jour, "code", code, "|", nb_vols, "vols")
    return code


# ---------------------------------------------------------
# 3. La boucle : un jour après l'autre
# ---------------------------------------------------------
nb_appels = 0
jour = DATE_DEBUT

while jour <= DATE_FIN:
    nom_fichier = f"data/afkl_{AEROPORT}_{jour}.json"

    if os.path.exists(nom_fichier):
        print(jour, "déjà collecté, on saute")

    elif nb_appels >= MAX_APPELS:
        print("Limite d'appels atteinte, on s'arrête.")
        break

    else:
        code = collecter_jour(jour)
        nb_appels = nb_appels + 1

        if code == 429:
            print("Trop de requêtes, on s'arrête.")
            break

        time.sleep(1.1)

    jour = jour + timedelta(days=1)

print("Appels effectués dans ce lancement :", nb_appels)