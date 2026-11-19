import json

with open("data/airlabs_LYS_1795085684.json", encoding="utf-8") as fichier:
    vols = json.load(fichier)

print(len(vols))

horaires = []
for vol in vols:
    if vol.get("dep_time") is not None:
        horaires.append(vol["dep_time"])

print(min(horaires))
print(max(horaires))