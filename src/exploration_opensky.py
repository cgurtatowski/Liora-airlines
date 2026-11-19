import requests
import json

url = "https://opensky-network.org/api/states/all"
parametres = {"lamin": 45.2, "lamax": 46.2, "lomin": 4.3, "lomax": 5.8}

reponse = requests.get(url, params=parametres)
print(reponse.status_code)

donnees = reponse.json()

premier_avion = donnees["states"][0]

for avion in donnees["states"]:
    callsign = avion[1]
    altitude = avion[7]

    if callsign is None:
        nom = "callsign inconnu"
    else:
        nom = callsign.strip()

    if altitude is None:
        print(nom, "altitude inconnue")
    else:
        print(nom, altitude * 3.28)
nom_fichier = f"data/opensky_{donnees['time']}.json"

with open(nom_fichier, "w", encoding="utf-8") as fichier:
    json.dump(donnees, fichier, ensure_ascii=False, indent=2)