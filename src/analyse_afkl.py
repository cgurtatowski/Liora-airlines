import json
from datetime import datetime

with open("data/afkl_LYS_1795168466.json", encoding="utf-8") as fichier:
    donnees = json.load(fichier)

for vol in donnees["operationalFlights"]:
    for troncon in vol["flightLegs"]:
        depart = troncon["departureInformation"]
        if depart["airport"]["code"] == "LYS":
            horaires = depart["times"]
            print(vol["id"], troncon.get("serviceTypeName"), vol.get("flightStatusPublic"))
            print("   champs remplis :", [k for k, v in horaires.items() if v is not None])

            if horaires.get("scheduled") and horaires.get("actual"):
                prevu = datetime.fromisoformat(horaires["scheduled"])
                reel = datetime.fromisoformat(horaires["actual"])
                retard = (reel - prevu).total_seconds() / 60
                print("   retard calculé :", retard)