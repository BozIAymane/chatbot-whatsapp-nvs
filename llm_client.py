import os
import requests
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# CONFIGURATION DU FOURNISSEUR LLM
# Changer LLM_PROVIDER dans le fichier .env pour switcher :
#   "groq"   → Groq Cloud API (Llama 3.3, gratuit, ultra rapide)
#   "ollama" → Ollama Cloud (Qwen, open source)
# ============================================================
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")

# --- Config Groq ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# --- Config Ollama ---
OLLAMA_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434") + "/api/chat"
OLLAMA_MODEL = "qwen2.5:7b"


def generer_reponse_llm(messages: list) -> str:
    """
    Envoie les messages au LLM choisi et retourne la réponse générée.
    
    Args:
        messages: Liste de dicts au format [{"role": "user/system/assistant", "content": "..."}]
    
    Returns:
        La réponse textuelle générée par le modèle.
    """

    if LLM_PROVIDER == "groq":
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": GROQ_MODEL,
            "messages": messages,
            "temperature": 0.5,
            "max_tokens": 500
        }
        response = requests.post(GROQ_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    elif LLM_PROVIDER == "ollama":
        payload = {
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "options": {"num_predict": 500}
        }
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        return response.json()["message"]["content"]

    else:
        raise ValueError(f"LLM_PROVIDER inconnu : {LLM_PROVIDER}")


# --- Test rapide si exécuté directement ---
if __name__ == "__main__":
    print(f"[LLM] Test du LLM ({LLM_PROVIDER})...")
    test_messages = [{"role": "user", "content": "Salam, bghit souris gaming sans fil, achno 3ndkom ?"}]
    try:
        reponse = generer_reponse_llm(test_messages)
        print(f"[OK] Reponse recue :\n{reponse}")
    except Exception as e:
        print(f"[ERREUR] : {e}")
