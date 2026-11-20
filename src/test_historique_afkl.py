import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()
cle = os.getenv("AFKL_API_KEY")

url = "https://api.airfranceklm.com/opendata/flightstatus"
entetes = {"API-Key": cle, "Accept": "application/hal+json"}

periodes = [
    ("2026-08-20T09:00:00Z", "2026-08-20T12:00:00Z"),
    ("2026-05-20T09:00:00Z", "2026-05-20T12:00:00Z"),
    ("2025-11-19T09:00:00Z", "2025-11-19T12:00:00Z"),
]

for debut, fin in periodes:
    parametres = {
    "startRange": "2026-11-13T00:00:00Z",
    "endRange": "2026-11-13T23:59:59Z",
    "origin": "LYS",
    "pageSize": 100,
}
    reponse = requests.get(url, headers=entetes, params=parametres)
    print(debut, reponse.status_code)

    if reponse.status_code == 200:
        print(reponse.json().get("page"))
    else:
        print(reponse.text[:300])

    print({k: v for k, v in reponse.headers.items() if "limit" in k.lower()})
    time.sleep(1.1)