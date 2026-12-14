import os
import sys
import json
import time
from datetime import date, timedelta, datetime

import requests
from dotenv import load_dotenv

# =========================================================
# Collecte mondiale des vols OPÉRÉS par Air France et KLM
# (API Flight Status d'Air France-KLM), avec pagination.
#
# Utilisation (chaque membre du groupe lance avec SON numéro) :
#     python src/collecte_globale_afkl.py 1
#     python src/collecte_globale_afkl.py 2   ... jusqu'à 4
#
# Répartition : les jours sont distribués à tour de rôle.
#   membre 1 -> jours 1, 5, 9...   membre 2 -> jours 2, 6, 10...
# Ainsi les 4 clés avancent toutes en partant des jours les plus
# anciens, qui sont ceux qui disparaissent en premier de l'API
# (historique d'environ 180 jours glissants).
#
# On peut relancer le script autant de fois qu'on veut :
# les pages déjà téléchargées sont sautées.
# =========================================================


# ---------------------------------------------------------
# 1. Réglages (à modifier ici, nulle part ailleurs)
# ---------------------------------------------------------
load_dotenv()
CLE = os.getenv("AFKL_API_KEY")
URL = "https://api.airfranceklm.com/opendata/flightstatus"
ENTETES = {"API-Key": CLE, "Accept": "application/hal+json"}

COMPAGNIES = "AF,KL"            # compagnies qui OPÈRENT le vol
DATE_DEBUT = date(2026, 6, 15)  # environ 180 jours avant le 11/12/2026
DATE_FIN = date(2026, 12, 10)   # hier
NB_MEMBRES = 1                  # 1 = je collecte seul (Mac) ; 2 = Mac + PC ; 4 = tout le groupe
MAX_APPELS = 95                 # on garde une marge sous le quota de 100/jour
PAUSE = 1.1                     # secondes entre deux appels (limite : 1/s)

DOSSIER = "data/afkl_global"
JOURNAL = "data/journal_collecte_globale.txt"


# ---------------------------------------------------------
# 2. Petites fonctions utilitaires
# ---------------------------------------------------------
def chemin_page(jour, numero_page):
    # Exemple : data/afkl_global/2026-06-15/page_003.json
    return f"{DOSSIER}/{jour}/page_{numero_page:03d}.json"


def ecrire_journal(texte):
    # On ajoute une ligne à la fin du journal, avec l'heure
    ligne = f"{datetime.now()} | {texte}\n"
    with open(JOURNAL, "a", encoding="utf-8") as journal:
        journal.write(ligne)
    print(texte)


def telecharger_page(jour, numero_page):
    # Fait UN appel à l'API pour une page d'une journée.
    # Renvoie (code HTTP, données ou None)
    parametres = {
        "startRange": f"{jour}T00:00:00Z",
        "endRange": f"{jour}T23:59:59Z",
        "operatingAirlineCode": COMPAGNIES,
        "pageSize": 100,
        "pageNumber": numero_page,
    }
    # timeout=30 : si l'API ne répond pas en 30 secondes, on abandonne
    # cet appel au lieu d'attendre indéfiniment
    try:
        reponse = requests.get(URL, headers=ENTETES, params=parametres, timeout=30)
    except requests.exceptions.RequestException as erreur:
        print(f"{jour} | page {numero_page} | pas de réponse ({type(erreur).__name__})")
        return 0, None  # code 0 = pas de réponse ; la page sera reprise au prochain lancement
    code = reponse.status_code

    if code != 200:
        return code, None

    donnees = reponse.json()

    # On sauvegarde la page dans son propre fichier
    os.makedirs(f"{DOSSIER}/{jour}", exist_ok=True)
    with open(chemin_page(jour, numero_page), "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, ensure_ascii=False)

    return code, donnees


def lire_nb_pages(jour):
    # Lit le nombre total de pages dans la page 0 déjà sauvegardée
    with open(chemin_page(jour, 0), encoding="utf-8") as fichier:
        donnees = json.load(fichier)
    return donnees["page"]["totalPages"]


# ---------------------------------------------------------
# 3. Quel membre lance le script ?
# ---------------------------------------------------------
if len(sys.argv) != 2:
    print("Indique ton numéro de membre, par exemple : python src/collecte_globale_afkl.py 1")
    sys.exit()

MEMBRE = int(sys.argv[1])
if MEMBRE < 1 or MEMBRE > NB_MEMBRES:
    print(f"Le numéro de membre doit être entre 1 et {NB_MEMBRES}")
    sys.exit()

# Liste de TOUS les jours, du plus ancien au plus récent
tous_les_jours = []
jour = DATE_DEBUT
while jour <= DATE_FIN:
    tous_les_jours.append(jour)
    jour = jour + timedelta(days=1)

# On garde un jour sur 4, en commençant au bon décalage
mes_jours = tous_les_jours[MEMBRE - 1::NB_MEMBRES]
print(f"Membre {MEMBRE} : {len(mes_jours)} jours à collecter, du {mes_jours[0]} au {mes_jours[-1]}")

os.makedirs(DOSSIER, exist_ok=True)


# ---------------------------------------------------------
# 4. La boucle principale : jour par jour, page par page
# ---------------------------------------------------------
nb_appels = 0
arret = False

for jour in mes_jours:
    if arret:
        break

    # --- Étape A : la page 0 (elle nous donne le nombre de pages) ---
    if os.path.exists(chemin_page(jour, 0)):
        nb_pages = lire_nb_pages(jour)
    else:
        if nb_appels >= MAX_APPELS:
            ecrire_journal("Limite d'appels atteinte, on s'arrête.")
            break

        code, donnees = telecharger_page(jour, 0)
        nb_appels = nb_appels + 1
        time.sleep(PAUSE)

        if code in (403, 429):
            ecrire_journal(f"{jour} | page 0 | code {code} : quota dépassé, on s'arrête.")
            break
        if code != 200:
            ecrire_journal(f"{jour} | page 0 | code {code} : jour sauté.")
            continue

        nb_pages = donnees["page"]["totalPages"]
        ecrire_journal(f"{jour} | page 0 | {donnees['page']['fullCount']} vols, {nb_pages} pages")

    # --- Étape B : les pages suivantes (1, 2, 3...) ---
    for numero_page in range(1, nb_pages):
        if os.path.exists(chemin_page(jour, numero_page)):
            continue  # déjà téléchargée lors d'un lancement précédent

        if nb_appels >= MAX_APPELS:
            ecrire_journal("Limite d'appels atteinte, on s'arrête.")
            arret = True
            break

        code, donnees = telecharger_page(jour, numero_page)
        nb_appels = nb_appels + 1
        time.sleep(PAUSE)

        if code in (403, 429):
            ecrire_journal(f"{jour} | page {numero_page} | code {code} : quota dépassé, on s'arrête.")
            arret = True
            break
        if code != 200:
            ecrire_journal(f"{jour} | page {numero_page} | code {code} : page sautée.")
            continue

        print(f"{jour} | page {numero_page + 1}/{nb_pages} ok")

    if not arret:
        print(f"{jour} : terminé")

print("Appels effectués dans ce lancement :", nb_appels)
