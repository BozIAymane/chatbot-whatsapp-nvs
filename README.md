# 🤖 Chatbot WhatsApp IA — NVS (Next Value Solutions)

Un chatbot intelligent intégré à WhatsApp, conçu pour assister les clients d'une boutique e-commerce marocaine dans leur parcours d'achat. Le système utilise l'architecture **RAG (Retrieval-Augmented Generation)** pour recommander des produits réels du catalogue, avec support multilingue (Darija, Français, Anglais).

## 🏗️ Architecture

```
Client WhatsApp
      |
      v
  Infobip API (Webhook)
      |
      v
  Flask Server (chatbot_api.py)
      |
      +---> RAG Engine (rag_engine.py) ---> ChromaDB (Base vectorielle)
      |
      +---> LLM Client (llm_client.py) ---> Groq Cloud (Llama 4 Scout)
      |
      v
  Reponse WhatsApp
```

## 🚀 Fonctionnalités

- **Recherche sémantique** : Recherche de produits par similarité via ChromaDB
- **Réponses contextuelles** : Génération de réponses naturelles via LLM (Groq Cloud)
- **Multilingue** : Darija marocaine, Français et Anglais
- **Mémoire conversationnelle** : Le bot se souvient des échanges précédents
- **Anti-hallucination** : Architecture RAG garantissant des recommandations basées uniquement sur le catalogue réel
- **Intégration WhatsApp** : Communication en temps réel via l'API Infobip

## 📁 Structure du projet

```
chatbot_whatsapp/
|-- chatbot_api.py          # Serveur Flask + Webhook WhatsApp
|-- llm_client.py           # Client LLM (Groq / Ollama)
|-- rag_engine.py           # Moteur de recherche RAG (ChromaDB)
|-- data_ingestion.py       # Indexation des produits dans ChromaDB
|-- test_chat.py            # Mode test local (terminal)
|-- requirements.txt        # Dependances Python
|-- data/
|   |-- produits.json       # Catalogue produits (format JSON)
|-- scraper/
|   |-- scrap_master.py     # Script de collecte de donnees
```

## ⚙️ Installation

```bash
# 1. Cloner le depot
git clone https://github.com/votre-username/chatbot-whatsapp-nvs.git
cd chatbot-whatsapp-nvs

# 2. Creer l'environnement virtuel
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# 3. Installer les dependances
pip install -r requirements.txt

# 4. Configurer les variables d'environnement
# Creer un fichier .env avec :
# LLM_PROVIDER=groq
# GROQ_API_KEY=votre_cle_groq
# INFOBIP_API_KEY=votre_cle_infobip
# INFOBIP_BASE_URL=votre_url_infobip
# INFOBIP_SENDER=votre_numero_sender
```

## 🧪 Utilisation

### Mode test local (sans WhatsApp)
```bash
python test_chat.py
```

### Mode production (avec WhatsApp)
```bash
# Terminal 1 : Lancer le serveur
python chatbot_api.py

# Terminal 2 : Exposer le serveur via Ngrok
ngrok http 5000
```

## 🛠️ Technologies

| Technologie | Role |
|---|---|
| Python 3.12 | Langage principal |
| Flask | Framework API |
| ChromaDB | Base de donnees vectorielle |
| Groq Cloud | Hebergement LLM |
| Llama 4 Scout | Modele de langage |
| Infobip | API WhatsApp Business |
| Ngrok | Tunnel HTTPS |

## 📊 Performances

| Critere | Resultat |
|---|---|
| Temps de reponse | < 3 secondes |
| Produits indexes | 1719 |
| Categories | 35 |
| Langues supportees | Darija, Francais, Anglais |

## 👤 Auteur

**Aymane Bozian**
- LinkedIn : [aymane-bozian](https://www.linkedin.com/in/aymane-bozian/)
- GitHub : [BozIAymane](https://github.com/BozIAymane)
- Email : aymanebozian@gmail.com

> Projet de Fin d'Etudes (PFE) — 2025/2026
