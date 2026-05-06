import os
import json
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from llm_client import generer_reponse_llm
from rag_engine import rechercher_produits

load_dotenv()
app = Flask(__name__)

# ============================================================
# CONFIGURATION INFOBIP
# ============================================================
INFOBIP_API_KEY = os.getenv("INFOBIP_API_KEY")
INFOBIP_BASE_URL = os.getenv("INFOBIP_BASE_URL")
INFOBIP_SENDER = os.getenv("INFOBIP_SENDER")
HISTORY_FILE = "whatsapp_history.json"

# ============================================================
# SYSTEM PROMPT
# ============================================================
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


# ============================================================
# GESTION DE L'HISTORIQUE
# ============================================================
def charger_historique():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            pass
    return {}


def sauvegarder_historique(historique):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(historique, f, ensure_ascii=False, indent=4)


# ============================================================
# ENVOI DE MESSAGE VIA INFOBIP
# ============================================================
def envoyer_whatsapp(numero, texte):
    """Envoie un message WhatsApp via l'API Infobip."""
    url = f"https://{INFOBIP_BASE_URL}/whatsapp/1/message/text"
    headers = {
        "Authorization": f"App {INFOBIP_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "from": INFOBIP_SENDER,
        "to": numero,
        "content": {
            "text": texte
        }
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        print(f"   [OK] Message envoye a {numero}")
    else:
        print(f"   [ERREUR] Infobip ({response.status_code}) : {response.text}")


# ============================================================
# LOGIQUE PRINCIPALE
# ============================================================
def traiter_message(numero, question):
    historique_global = charger_historique()

    if numero not in historique_global:
        historique_global[numero] = []
        print(f"   [NEW] Nouveau client : {numero}")

    # 1. Recherche RAG
    print(f"   [RAG] Recherche en cours...")
    contexte_produits = rechercher_produits(question)

    # 2. Construction du prompt
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n\n" + contexte_produits}
    ]
    messages += historique_global[numero][-10:]
    messages.append({"role": "user", "content": question})

    # 3. Appel LLM
    print(f"   [LLM] Generation de la reponse...")
    reponse = generer_reponse_llm(messages)

    # 4. Sauvegarder
    historique_global[numero].append({"role": "user", "content": question})
    historique_global[numero].append({"role": "assistant", "content": reponse})
    sauvegarder_historique(historique_global)

    return reponse


# ============================================================
# ROUTE WEBHOOK INFOBIP
# ============================================================
@app.route("/webhook", methods=["POST"])
def webhook():
    """Recoit les messages WhatsApp entrants via Infobip."""
    body = request.json
    print(f"\n[DEBUG] JSON recu : {json.dumps(body, indent=2, default=str)[:1000]}")

    try:
        numero = None
        texte = None

        # Format Infobip : sender, content[0].text
        if "results" in body:
            for msg in body["results"]:
                numero = msg.get("sender", "") or msg.get("from", "")
                content = msg.get("content", [])
                if isinstance(content, list) and len(content) > 0:
                    texte = content[0].get("text", "") or content[0].get("cleanText", "")
                elif isinstance(content, dict):
                    texte = content.get("text", "")

        # Format 2 : MO_OTT_CONTACT
        elif "from" in body:
            numero = body.get("from", "")
            texte = body.get("text", "") or body.get("message", "")

        # Format 3 : Direct message
        elif "messages" in body:
            msg = body["messages"][0]
            numero = msg.get("from", "")
            texte = msg.get("text", {}).get("body", "")

        if numero and texte:
            print(f"\n{'='*60}")
            print(f"[WhatsApp] << Message de {numero} : {texte}")
            print(f"{'='*60}")

            reponse = traiter_message(numero, texte)
            envoyer_whatsapp(numero, reponse)

            print(f"[WhatsApp] >> Reponse envoyee !")
            print(f"{'='*60}\n")
        else:
            print(f"[WARN] Message sans texte ou numero. from={numero}, text={texte}")

    except Exception as e:
        print(f"[Webhook] [ERREUR] {e}")

    return jsonify({"status": "ok"}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running", "provider": "infobip"}), 200


# ============================================================
# DEMARRAGE
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("[SERVER] CHATBOT WHATSAPP NVS -- Serveur demarre !")
    print(f"   LLM Provider  : {os.getenv('LLM_PROVIDER', 'groq')}")
    print(f"   WhatsApp API  : Infobip")
    print(f"   Webhook URL   : http://localhost:5000/webhook")
    print("=" * 60)
    app.run(port=5000, debug=True)
