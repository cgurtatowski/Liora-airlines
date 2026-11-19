import requests

url = "https://opensky-network.org/api/states/all"
parametres = {"lamin": 45.2, "lamax": 46.2, "lomin": 4.3, "lomax": 5.8}

reponse = requests.get(url, params=parametres)
print(reponse.status_code)

donnees = reponse.json()

#print(donnees)

#print(donnees["states"][0])

premier_avion = donnees["states"][0]
#print(premier_avion[1].strip())
#print(premier_avion[7])

#print(len(donnees["states"]))
#print(len(donnees))
#print(len(premier_avion))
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