import json
from datetime import datetime
from statistics import median

# ---------------------------------------------------------
# 1. Ouvrir le fichier sauvegardé (aucun appel à l'API)
# ---------------------------------------------------------
with open("data/afkl_LYS_2026-06-01.json", encoding="utf-8") as fichier:
    donnees = json.load(fichier)

# ---------------------------------------------------------
# 2. Préparer les compteurs (ils sont vides au départ)
# ---------------------------------------------------------
nb_trains = 0
retards = []            # les retards en minutes, un par vol
avec_horaire = {}       # compagnie -> nombre de vols AVEC horaire réel
sans_horaire = {}       # compagnie -> nombre de vols SANS horaire réel
statuts_sans = {}       # statut -> nombre de vols SANS horaire réel

# ---------------------------------------------------------
# 3. Parcourir tous les vols
# ---------------------------------------------------------
for vol in donnees["operationalFlights"]:
    compagnie = vol["airline"]["code"]
    statut = vol.get("flightStatusPublic")

    # Un vol peut avoir plusieurs tronçons : on les parcourt tous
    for troncon in vol["flightLegs"]:
        depart = troncon["departureInformation"]

        # On ne garde que le tronçon qui part de Lyon
        if depart["airport"]["code"] == "LYS":

            if troncon.get("serviceType") == "U":
                # U = train : on le compte, puis on l'ignore
                nb_trains = nb_trains + 1

            else:
                # C'est un avion : on regarde ses horaires
                horaires = depart["times"]
                prevu = horaires.get("scheduled")
                reel = horaires.get("actual")

                if prevu is not None and reel is not None:
                    # Horaire réel connu : on calcule le retard en minutes
                    date_prevue = datetime.fromisoformat(prevu)
                    date_reelle = datetime.fromisoformat(reel)
                    retard = (date_reelle - date_prevue).total_seconds() / 60
                    retards.append(retard)

                    # +1 pour cette compagnie (0 si c'est sa première fois)
                    avec_horaire[compagnie] = avec_horaire.get(compagnie, 0) + 1

                else:
                    # Horaire réel absent : on note qui et quel statut
                    sans_horaire[compagnie] = sans_horaire.get(compagnie, 0) + 1
                    statuts_sans[statut] = statuts_sans.get(statut, 0) + 1

# ---------------------------------------------------------
# 4. Afficher les résultats
# ---------------------------------------------------------
print("trains ignorés :", nb_trains)
print("avions avec horaire réel :", len(retards))
print("avec horaire réel, par compagnie :", avec_horaire)
print("sans horaire réel, par compagnie :", sans_horaire)
print("statuts des vols sans horaire réel :", statuts_sans)

if len(retards) > 0:
    print("retard min :", min(retards))
    print("retard max :", max(retards))
    print("retard moyen :", sum(retards) / len(retards))
    print("retard médian :", median(retards))

    # Combien de vols dépassent 15 minutes de retard ?
    nb_en_retard = 0
    for retard in retards:
        if retard > 15:
            nb_en_retard = nb_en_retard + 1
    print("vols avec plus de 15 min de retard :", nb_en_retard, "sur", len(retards))