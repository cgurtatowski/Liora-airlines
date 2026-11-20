import json
from datetime import datetime

with open("data/afkl_LYS_2026-06-01.json", encoding="utf-8") as fichier:
    donnees = json.load(fichier)

types = {}
avec_reel = 0
retards = []

for vol in donnees["operationalFlights"]:
    for troncon in vol["flightLegs"]:
        depart = troncon["departureInformation"]
        if depart["airport"]["code"] != "LYS":
            continue

        type_service = troncon.get("serviceType")
        types[type_service] = types.get(type_service, 0) + 1
        if type_service == "U":
            continue

        horaires = depart["times"]
        if horaires.get("scheduled") and horaires.get("actual"):
            avec_reel += 1
            prevu = datetime.fromisoformat(horaires["scheduled"])
            reel = datetime.fromisoformat(horaires["actual"])
            retards.append((reel - prevu).total_seconds() / 60)

print("types de service :", types)
print("avions avec horaire réel :", avec_reel)
if retards:
    print("retard min :", min(retards))
    print("retard max :", max(retards))
    print("retard moyen :", sum(retards) / len(retards))