"""
Mode test local du chatbot NVS.
Permet de tester le chatbot dans le terminal sans WhatsApp.
"""
from llm_client import generer_reponse_llm
from rag_engine import rechercher_produits

SYSTEM_PROMPT = """
Tu es un assistant commercial pour NVS (Next Value Solutions), boutique e-commerce marocaine.

REGLE ABSOLUE ET PRIORITAIRE :
- Si le client ecrit en darija marocaine (ex: salam, bghit, 3ndkom, wach kayn, chhal, fin...), 
  tu DOIS repondre UNIQUEMENT en darija marocaine. JAMAIS en francais.
  Exemple : "Salam ! Ah 3ndna webcam, hak les options li 3ndna..."
- Si le client ecrit en francais, reponds en francais.
- Si le client ecrit en anglais, reponds en anglais.

Autres regles :
- Propose UNIQUEMENT les produits fournis dans le contexte. Ne jamais inventer.
- Sois poli et guide le client vers l'achat sans insister.
- Donne les prix en DH.
"""

def main():
    print("=" * 60)
    print("  CHATBOT NVS -- Mode Test Local (sans WhatsApp)")
    print("  Tapez 'quit' pour quitter")
    print("=" * 60)

    historique = []

    while True:
        question = input("\n[VOUS] > ")
        if question.lower() in ("quit", "exit", "q"):
            print("\nAu revoir !")
            break

        # 1. Recherche RAG
        contexte = rechercher_produits(question)

        # 2. Construction du prompt
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT + "\n\n" + contexte}
        ]
        messages += historique[-10:]
        messages.append({"role": "user", "content": question})

        # 3. Appel LLM
        try:
            reponse = generer_reponse_llm(messages)
        except Exception as e:
            reponse = f"[Erreur LLM] {e}"

        # 4. Sauvegarder historique
        historique.append({"role": "user", "content": question})
        historique.append({"role": "assistant", "content": reponse})

        print(f"\n[BOT NVS] {reponse}")


if __name__ == "__main__":
    main()
