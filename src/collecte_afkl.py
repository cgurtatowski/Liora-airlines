import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()
CLE = os.getenv("AFKL_API_KEY")
URL = "https://api.airfranceklm.com/opendata/flightstatus"
ENTETES = {"API-Key": CLE, "Accept": "application/hal+json"}


def collecter_jour(jour, aeroport="LYS"):
    parametres = {
        "startRange": f"{jour}T00:00:00Z",
        "endRange": f"{jour}T23:59:59Z",
        "origin": aeroport,
        "pageSize": 100,
    }
    reponse = requests.get(URL, headers=ENTETES, params=parametres)

    if reponse.status_code != 200:
        print(jour, reponse.status_code, reponse.text[:200])
        return None

    donnees = reponse.json()
    page = donnees["page"]
    if page["totalPages"] > 1:
        print("ATTENTION : plusieurs pages, des vols manquent", jour)

    nom = f"data/afkl_{aeroport}_{jour}.json"
    with open(nom, "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, ensure_ascii=False, indent=2)
    print(jour, reponse.status_code, page["fullCount"], "vols ->", nom)
    return donnees


collecter_jour("2026-06-01")