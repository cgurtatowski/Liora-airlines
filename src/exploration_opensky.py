import requests

url = "https://opensky-network.org/api/states/all"
parametres = {"lamin": 45.2, "lamax": 46.2, "lomin": 4.3, "lomax": 5.8}

reponse = requests.get(url, params=parametres)
print(reponse.status_code)

donnees = reponse.json()

#print(donnees)

#print(donnees["states"][0])

premier_avion = donnees["states"][0]
print(premier_avion[1].strip())
print(premier_avion[7])

print(len(donnees["states"]))
print(len(donnees))
print(len(premier_avion))