import os
import requests
from dotenv import load_dotenv

# ---------------------------------------------------------
# But : vérifier si l'API accepte un filtre par compagnie
# (AF + KL seulement). Ce script ne fait qu'UN seul appel.
# Si le filtre marche : le nombre de vols baisse fortement
# et on ne voit plus que AF / KL dans les compagnies.
# Si le filtre est ignoré : on retrouve ~10 716 vols.
# ---------------------------------------------------------
load_dotenv()
CLE = os.getenv("AFKL_API_KEY")
URL = "https://api.airfranceklm.com/opendata/flightstatus"
ENTETES = {"API-Key": CLE, "Accept": "application/hal+json"}

JOUR = "2026-11-19"

parametres = {
    "startRange": f"{JOUR}T00:00:00Z",
    "endRange": f"{JOUR}T23:59:59Z",
    "carrierCode": "AF,KL",
    "pageSize": 100,
}

reponse = requests.get(URL, headers=ENTETES, params=parametres)
print("Code :", reponse.status_code)

if reponse.status_code != 200:
    print(reponse.text[:300])
else:
    donnees = reponse.json()
    page = donnees["page"]
    print("Infos de page :", page)

    nb_pages = page["totalPages"]
    print()
    print("Vols sur la journée :", page["fullCount"])
    print("Appels nécessaires pour 1 jour :", nb_pages)
    print("Appels pour 180 jours :", nb_pages * 180)
    print("Jours de collecte avec 4 clés :", round(nb_pages * 180 / 400, 1))

    compagnies = {}
    for vol in donnees["operationalFlights"]:
        code = vol["airline"]["code"]
        compagnies[code] = compagnies.get(code, 0) + 1
    print()
    print("Compagnies dans la 1re page :", compagnies)
