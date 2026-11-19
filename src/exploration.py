import requests

# Appel valide
reponse = requests.get("https://api.github.com")
donnees = reponse.json()

print(reponse.status_code)
print(type(donnees))
print(donnees["emojis_url"])

if reponse.status_code == 200:
    print("Succès :", reponse.status_code)
else:
    print("Erreur :", reponse.status_code)

# Appel sur une adresse qui n'existe pas
mauvaise = requests.get("https://api.github.com/nimportequoi")

print(mauvaise.status_code)
print(mauvaise.json())

if reponse.status_code == 200:
    print("Succès :", reponse.status_code)
else:
    print("Erreur :", reponse.status_code)