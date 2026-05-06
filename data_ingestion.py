import json
import chromadb
from chromadb.utils import embedding_functions

# ============================================================
# Script d'ingestion du catalogue produits dans ChromaDB
# À exécuter UNE SEULE FOIS (ou à chaque mise à jour du catalogue)
# ============================================================

# Connexion à ChromaDB (stockage persistant sur disque)
client = chromadb.PersistentClient(path="./chroma_db")
emb_fn = embedding_functions.DefaultEmbeddingFunction()

# Supprimer l'ancienne collection si elle existe (pour ré-indexation propre)
try:
    client.delete_collection("produits")
    print("[OK] Ancienne collection supprimee.")
except:
    pass

collection = client.create_collection("produits", embedding_function=emb_fn)

# Charger les produits depuis le fichier JSON
FICHIER_PRODUITS = "data/produits.json"

print(f"[LOAD] Chargement des produits depuis {FICHIER_PRODUITS}...")

with open(FICHIER_PRODUITS, "r", encoding="utf-8") as f:
    produits = json.load(f)

print(f"[INFO] {len(produits)} produits trouves dans le fichier.")

# Transformer chaque produit en texte descriptif puis en vecteur
documents, ids, metadatas = [], [], []

for i, p in enumerate(produits):
    # Construire un texte riche et descriptif pour chaque produit
    texte = (
        f"Produit : {p.get('nom', 'Inconnu')}. "
        f"Description : {p.get('description', 'Pas de description')}. "
        f"Prix : {p.get('prix', 'N/A')} DH. "
        f"Catégorie : {p.get('categorie', 'Général')}."
    )

    documents.append(texte)
    ids.append(f"PRD{i:04d}")
    metadatas.append({
        "prix": str(p.get("prix", "")),
        "categorie": p.get("categorie", ""),
        "nom": p.get("nom", "")
    })

# Indexer dans ChromaDB par lots de 100 (pour éviter les erreurs mémoire)
BATCH_SIZE = 100
for i in range(0, len(documents), BATCH_SIZE):
    batch_docs = documents[i:i + BATCH_SIZE]
    batch_ids = ids[i:i + BATCH_SIZE]
    batch_meta = metadatas[i:i + BATCH_SIZE]
    collection.add(documents=batch_docs, ids=batch_ids, metadatas=batch_meta)
    print(f"   [OK] Lot {i // BATCH_SIZE + 1} indexe ({len(batch_docs)} produits)")

print(f"\n[DONE] TERMINE ! {len(documents)} produits indexes dans ChromaDB avec succes !")
print(f"   Base vectorielle stockee dans : ./chroma_db/")
