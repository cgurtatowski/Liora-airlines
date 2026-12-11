import csv
import glob
import json

# =========================================================
# Extrait la liste des aéroports à partir des pages AFKL déjà
# collectées (data/afkl_global/...). AUCUN appel à l'API.
#
# Résultat : data/aeroports.csv avec, pour chaque aéroport,
# son code, son nom, sa ville, son pays, ses coordonnées GPS
# et le nombre de vols qui y passent (départs + arrivées).
# Ce fichier servira ensuite à demander la météo.
# =========================================================

DOSSIER = "data/afkl_global"
FICHIER_SORTIE = "data/aeroports.csv"

# Dictionnaire : code aéroport -> infos de l'aéroport
aeroports = {}


def ajouter_aeroport(info):
    # info = le bloc "airport" d'un départ ou d'une arrivée
    code = info["code"]

    if code not in aeroports:
        location = info.get("location", {})
        aeroports[code] = {
            "code": code,
            "nom": info.get("nameLangTranl", info.get("name")),
            "ville": info["city"].get("nameLangTranl", info["city"].get("name")),
            "pays": info["city"]["country"]["code"],
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude"),
            "nb_vols": 0,
        }

    aeroports[code]["nb_vols"] = aeroports[code]["nb_vols"] + 1


# ---------------------------------------------------------
# On parcourt toutes les pages, tous les vols, tous les tronçons
# (un vol peut avoir plusieurs tronçons = "legs", ex : escale)
# ---------------------------------------------------------
fichiers = sorted(glob.glob(f"{DOSSIER}/*/page_*.json"))
print("Pages lues :", len(fichiers))

for nom_fichier in fichiers:
    with open(nom_fichier, encoding="utf-8") as fichier:
        donnees = json.load(fichier)

    for vol in donnees.get("operationalFlights", []):
        for troncon in vol.get("flightLegs", []):  # certains vols n'ont pas de tronçons
            ajouter_aeroport(troncon["departureInformation"]["airport"])
            ajouter_aeroport(troncon["arrivalInformation"]["airport"])


# ---------------------------------------------------------
# On trie du plus fréquenté au moins fréquenté, puis on écrit le CSV
# ---------------------------------------------------------
liste = sorted(aeroports.values(), key=lambda a: a["nb_vols"], reverse=True)

colonnes = ["code", "nom", "ville", "pays", "latitude", "longitude", "nb_vols"]
with open(FICHIER_SORTIE, "w", encoding="utf-8", newline="") as fichier:
    ecrivain = csv.DictWriter(fichier, fieldnames=colonnes)
    ecrivain.writeheader()
    ecrivain.writerows(liste)

sans_gps = [a["code"] for a in liste if a["latitude"] is None]

print("Aéroports trouvés :", len(liste))
print("Sans coordonnées GPS :", sans_gps if sans_gps else "aucun")
print("Top 10 :")
for a in liste[:10]:
    print(f"  {a['code']}  {a['ville']:<20} {a['pays']}  {a['nb_vols']} passages")
print("Fichier écrit :", FICHIER_SORTIE)
