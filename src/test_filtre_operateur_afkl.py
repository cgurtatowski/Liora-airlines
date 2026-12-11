import os
import time
import requests
from dotenv import load_dotenv

# ---------------------------------------------------------
# But : trouver le paramètre qui garde seulement les vols
# OPÉRÉS par AF ou KL (pas les vols Delta vendus sous un
# numéro AF/KL). On teste 3 pistes = 3 appels en tout.
# Une piste "marche" si le nombre de vols baisse nettement
# sous 7 360 et que DL disparaît des compagnies.
# ---------------------------------------------------------
load_dotenv()
CLE = os.getenv("AFKL_API_KEY")
URL = "https://api.airfranceklm.com/opendata/flightstatus"
ENTETES = {"API-Key": CLE, "Accept": "application/hal+json"}

JOUR = "2026-11-19"

# Les 3 pistes à tester : chacune ajoute un paramètre différent
pistes = {
    "operatingAirlineCode": {"operatingAirlineCode": "AF,KL"},
    "carrierCode + codeshareType": {"carrierCode": "AF,KL", "codeshareType": "OperatingOnly"},
    "carrierCode + operatingAirlineCode": {"carrierCode": "AF,KL", "operatingAirlineCode": "AF,KL"},
}

for nom_piste, filtre in pistes.items():
    parametres = {
        "startRange": f"{JOUR}T00:00:00Z",
        "endRange": f"{JOUR}T23:59:59Z",
        "pageSize": 100,
    }
    parametres.update(filtre)

    reponse = requests.get(URL, headers=ENTETES, params=parametres)
    print("=== Piste :", nom_piste, "| code", reponse.status_code)

    if reponse.status_code != 200:
        print(reponse.text[:200])
    else:
        donnees = reponse.json()
        page = donnees["page"]

        compagnies = {}
        for vol in donnees.get("operationalFlights", []):
            code = vol["airline"]["code"]
            compagnies[code] = compagnies.get(code, 0) + 1

        print("Vols :", page["fullCount"], "| pages :", page["totalPages"])
        print("Compagnies 1re page :", compagnies)
    print()

    time.sleep(1.1)  # quota : 1 appel par seconde maximum
