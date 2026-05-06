import chromadb
from chromadb.utils import embedding_functions

# Connexion à la base vectorielle ChromaDB (stockage persistant sur disque)
client = chromadb.PersistentClient(path="./chroma_db")
emb_fn = embedding_functions.DefaultEmbeddingFunction()
collection = client.get_or_create_collection("produits", embedding_function=emb_fn)


def rechercher_produits(question: str, n_resultats: int = 3) -> str:
    """
    Recherche les produits les plus pertinents dans ChromaDB
    selon la similarité sémantique avec la question du client.
    
    Args:
        question: La requête du client en langage naturel.
        n_resultats: Le nombre de produits à retourner (défaut: 3).
    
    Returns:
        Un texte contenant les produits les plus pertinents, prêt
        à être injecté dans le prompt du LLM.
    """
    resultats = collection.query(query_texts=[question], n_results=n_resultats)

    if not resultats["documents"][0]:
        return "Aucun produit correspondant trouvé dans notre catalogue."

    contexte = "Voici les produits disponibles correspondant à la demande du client :\n\n"
    for i, doc in enumerate(resultats["documents"][0]):
        contexte += f"Produit {i+1} : {doc}\n\n"

    return contexte


# --- Test rapide si exécuté directement ---
if __name__ == "__main__":
    print("[RAG] Test du moteur RAG...")
    questions_test = [
        "souris gaming sans fil",
        "cle usb 64 go",
        "webcam pour visioconference"
    ]
    for q in questions_test:
        print(f"\n> Question : '{q}'")
        print(rechercher_produits(q))
        print("-" * 50)
