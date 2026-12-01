#!/usr/bin/env python3
"""
Prévient Bing, Yandex, Seznam… (protocole IndexNow) que les pages du site ont changé.

    python3 _build/indexnow.py

À lancer après chaque « git push », une fois le site en ligne (1 à 2 minutes).
La clé est dans _build/indexnow.key, et le fichier <clé>.txt à la racine du site la prouve.
"""
import json
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CLE = (RACINE / "_build" / "indexnow.key").read_text().strip()
URLS = [l.strip() for l in (RACINE / "sitemap.txt").read_text().splitlines() if l.strip()]
DONNEES = json.dumps({"host": "studio-flexarion.github.io", "key": CLE,
                      "keyLocation": f"https://studio-flexarion.github.io/{CLE}.txt", "urlList": URLS}).encode()

for api in ["https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"]:
    req = urllib.request.Request(api, data=DONNEES, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        print(api, "→", urllib.request.urlopen(req, timeout=30).status)
    except Exception as e:
        print(api, "→ erreur :", e)
print(len(URLS), "pages signalées")
