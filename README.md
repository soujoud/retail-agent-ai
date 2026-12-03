# 🏃 Assistant Décisionnel Magasin — Agent IA Retail

Prototype d'assistant conversationnel d'aide à la décision conçu pour aider les directeurs et équipes de magasin à piloter leurs rayons en croisant automatiquement des **données chiffrées (SQL)** et des **procédures métiers internes (RAG)**.

---

## 🎯 Problématique & Objectif
Dans un environnement retail, les responsables de rayon doivent prendre des décisions rapides à partir d'indicateurs de performance (chiffre d'affaires, objectifs, ruptures de stock) et de règles opérationnelles dispersées.

Cet agent IA permet aux équipes terrain non techniques d'interroger leurs données en langage naturel et d'obtenir une synthèse claire accompagnée d'un plan d'action concret.

---

## 🛠️ Architecture & Stack Technique
* **Orchestration Agentique :** `LangGraph` (boucle *ReAct* avec *Tool Calling* dynamique)
* **Modèle de Langage (LLM) :** `Groq API` (`openai/gpt-oss-120b`, température à `0` pour maximiser la fiabilité)
* **Outil 1 — Text-to-SQL :** `SQLite` & `Python` (interrogation autonome de la table `ventes_rayons` : CA hebdomadaire, objectifs, taux de rupture)
* **Outil 2 — Recherche Documentaire (RAG) :** Extraction des règles merchandising et procédures de réassort internes
* **Interface Conversationnelle :** `Streamlit`

---

## 🖼️ Démonstration de l'interface

*(Glissez-déposez vos captures d'écran juste ici sous cette ligne dans l'éditeur GitHub)*


---

## 🚀 Installation et exécution en local

1. **Cloner le dépôt :**
```bash
git clone https://github.com
cd retail-agent-ai
```

2. **Créer un environnement virtuel et installer les dépendances :**
```bash
python3 -m venv venv
source venv/bin/activate
pip install langchain langchain-groq langgraph streamlit groq
```

3. **Configurer la clé API Groq et lancer l'application :**
```bash
export GROQ_API_KEY="votre_cle_api_groq"
streamlit run app.py
```
## 🖼️ Captures d'écran de l'application

### 1. Analyse des ventes (SQL) et diagnostic du rayon en difficulté
<img width="912" height="528" alt="" src="https://github.com/user-attachments/assets/97e326a3-245d-4962-a210-43a0ad608b54" />

### 2. Recommandations opérationnelles issues du guide retail (RAG)
<img width="848" height="475" alt="Capture d’écran 2026-12-03 à 01 45 01" src="https://github.com/user-attachments/assets/7578ae99-39ea-418a-84f7-8b4ae30289f5" />

---

## 👤 Auteur
**Nasima Melyani** — MBA Big Data & Intelligence Artificielle (ESG Paris) | Spécialiste Data, Produit & IA Générative
