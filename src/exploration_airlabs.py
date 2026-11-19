import os
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()
cle = os.getenv("AIRLABS_API_KEY")

url = "https://airlabs.co/api/v9/schedules"
parametres = {"api_key": cle, "dep_iata": "LYS", "limit": 50}

reponse = requests.get(url, params=parametres)
print(reponse.status_code)
donnees = reponse.json()

if "error" in donnees:
    print(donnees["error"])
else:
    vols = donnees["response"]
    nom = f"data/airlabs_LYS_{int(time.time())}.json"
    with open(nom, "w", encoding="utf-8") as fichier:
        json.dump(vols, fichier, ensure_ascii=False, indent=2)
    print(nom, len(vols))
    print(donnees["request"].get("has_more"))