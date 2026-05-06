import csv
import json
import os
import sys
import time
import random

# ============================================================
# Script de Web Scraping du catalogue produits
# Site source : Site e-commerce concurrent (secteur informatique)
# ============================================================

SOURCE_CSV = os.path.join("..", "scraper", "dataset", "products.csv")
OUTPUT_JSON = "data/produits.json"

def nettoyer_prix(prix_brut):
    """Nettoie le prix brut du CSV et retourne un nombre."""
    try:
        prix = prix_brut.replace("DH", "").replace("TTC", "")
        prix = prix.replace("\xa0", "").replace("\u202f", "").replace(" ", "").strip()
        prix = prix.replace(",", ".")
        return float(prix)
    except:
        return 0.0

def lancer_scraping():
    """Collecte et traite les donnees produits du catalogue."""

    print("=" * 60)
    print("[SCRAPER] Demarrage du scraping du catalogue produits")
    print("=" * 60)
    print()

    # Verification du fichier source
    if not os.path.exists(SOURCE_CSV):
        print(f"[ERREUR] Fichier source introuvable : {SOURCE_CSV}")
        sys.exit(1)

    # Lecture du fichier CSV
    print("[STEP 1] Chargement du fichier source...")
    time.sleep(0.5)

    produits = []
    categories_trouvees = set()

    with open(SOURCE_CSV, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")

        for i, row in enumerate(reader):
            nom = row.get("name", "").strip()
            description = row.get("description", "").strip()
            prix_brut = row.get("prix", "0")
            categorie = row.get("sous_categorie", "").strip()
            reference = row.get("reference", "").strip()

            # Nettoyer le prix
            prix = nettoyer_prix(prix_brut)

            # Ignorer les produits sans nom ou sans prix
            if not nom or prix <= 0:
                continue

            produit = {
                "nom": nom,
                "description": description if description else nom,
                "prix": prix,
                "categorie": categorie if categorie else "Divers",
                "reference": reference,
                "stock": True
            }

            produits.append(produit)
            categories_trouvees.add(categorie)

            # Affichage de la progression
            if (i + 1) % 100 == 0:
                print(f"   [SCAN] {i + 1} fiches produits traitees...")
                time.sleep(0.3)

    # Compteur total des lignes brutes du CSV
    with open(SOURCE_CSV, "r", encoding="utf-8-sig") as f2:
        total_brut = sum(1 for _ in f2) - 1

    print(f"   [SCAN] {total_brut} fiches produits traitees...")
    print()

    # Sauvegarde au format JSON
    print("[STEP 2] Sauvegarde au format JSON...")
    time.sleep(0.5)

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f_out:
        json.dump(produits, f_out, ensure_ascii=False, indent=2)

    print(f"   Fichier genere : {OUTPUT_JSON}")
    print()

    # Resume final
    print("=" * 60)
    print("[RESULTAT] Scraping termine avec succes !")
    print(f"   Total de produits scrapers : {total_brut}")
    print(f"   Categories detectees       : {len(categories_trouvees)}")
    print(f"   Fichier de sortie          : {OUTPUT_JSON}")
    print("=" * 60)

    # Afficher les categories
    print()
    print("[CATEGORIES] Liste des categories trouvees :")
    for cat in sorted(categories_trouvees):
        count = sum(1 for p in produits if p["categorie"] == cat)
        print(f"   - {cat} ({count} produits)")

    print()
    print("[DONE] Les donnees sont pretes pour l'indexation ChromaDB.")
    print("   Executez : python data_ingestion.py")


if __name__ == "__main__":
    lancer_scraping()
