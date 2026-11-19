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

exploitants = set()
statuts = {}

for vol in vols:
    if vol.get("cs_flight_iata") is None:
        exploitants.add(vol.get("airline_iata"))
    s = vol.get("status")
    statuts[s] = statuts.get(s, 0) + 1

print(exploitants)
print(statuts)
print([v["dep_time"] for v in vols[:5]])
print([v["dep_time"] for v in vols[-5:]])