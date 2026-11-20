import os
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()
cle = os.getenv("AFKL_API_KEY")

url = "https://api.airfranceklm.com/opendata/flightstatus"
entetes = {"API-Key": cle, "Accept": "application/hal+json"}
parametres = {
    "startRange": "2026-11-19T09:00:00Z",
    "endRange": "2026-11-19T12:00:00Z",
    "origin": "LYS",
    "pageSize": 5,
}

# 1. L'appel (le même qu'avant)
reponse = requests.get(url, headers=entetes, params=parametres)
print(reponse.status_code)

# 2. Le nouveau bloc : lire, sauvegarder, afficher
donnees = reponse.json()
print(donnees.get("page"))

nom = f"data/afkl_LYS_{int(time.time())}.json"
with open(nom, "w", encoding="utf-8") as fichier:
    json.dump(donnees, fichier, ensure_ascii=False, indent=2)
print(nom)

vols = donnees["operationalFlights"]
for vol in vols:
    print(vol["id"], vol["airline"]["code"], vol["route"], vol.get("flightStatusPublic"))