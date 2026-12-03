import re, sqlite3, uuid
import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

# La cle API est lue par ChatGroq dans la variable d'environnement GROQ_API_KEY.
DB_PATH = "magasin.db"


# ---------------------------------------------------------------- Donnees
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS ventes_rayons")
    c.execute("CREATE TABLE ventes_rayons (rayon TEXT, ca_semaine INT, objectif_ca INT, taux_rupture_stock REAL)")
    c.executemany("INSERT INTO ventes_rayons VALUES (?,?,?,?)", [
        ("Running", 15200, 14000, 4.5),
        ("Velo", 9800, 13500, 18.2),
        ("Randonnee", 12400, 11000, 2.1),
        ("Fitness", 8900, 9500, 6.0),
    ])
    conn.commit()
    conn.close()


DOCS = [
    "Procedure Rupture Stock : Si le taux de rupture depasse 15%, declencher un reassort d urgence aupres de l entrepot regional et mettre en avant les produits substituts en tete de gondole.",
    "Procedure Sous-performance CA : Si un rayon est sous son objectif de plus de 10%, verifier l affichage promotionnel et organiser une animation vendeur le week-end.",
    "Bonnes pratiques Running & Randonnee : Les rayons depassant leur objectif doivent maintenir leur stock tampon a +20% avant les periodes de vacances.",
]


# ---------------------------------------------------------------- Securite SQL
# Verrou 1 : validation de la requete (une seule instruction, SELECT uniquement).
# En production, remplacer par un vrai parseur (ex. sqlglot) et un filtre RBAC par magasin.
FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|attach|detach|pragma|vacuum)\b", re.I
)


def verifier_select(query: str) -> str:
    q = query.strip().rstrip(";").strip()
    if ";" in q:
        raise ValueError("Une seule requete est autorisee.")
    if not re.match(r"(?is)^select\b", q):
        raise ValueError("Seules les requetes SELECT sont autorisees.")
    if FORBIDDEN.search(q):
        raise ValueError("Mot-cle d'ecriture interdit.")
    return q


# ---------------------------------------------------------------- Outils
@tool
def requete_ventes_sql(query: str) -> str:
    """Execute une requete SQL SELECT sur la table ventes_rayons (colonnes: rayon, ca_semaine, objectif_ca, taux_rupture_stock)."""
    conn = None
    try:
        q = verifier_select(query)
        # Verrou 2 : connexion SQLite en lecture seule (mode=ro).
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute(q)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        return f"Colonnes: {cols}\nResultats: {rows}"
    except Exception as e:
        return f"Erreur SQL : {e}"
    finally:
        if conn:
            conn.close()


@tool
def consulter_guide_retail(mot_cle: str) -> str:
    """Recherche les procedures et recommandations merchandising dans le guide interne du magasin."""
    matches = [d for d in DOCS if any(m in d.lower() for m in mot_cle.lower().split())]
    return "\n".join(matches if matches else DOCS)


# ---------------------------------------------------------------- Agent
@st.cache_resource
def get_agent():
    """Cree la base et l'agent une seule fois par processus Streamlit.
    Le MemorySaver doit survivre aux rechargements du script, sinon la memoire est perdue."""
    init_db()
    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)
    return create_react_agent(
        llm,
        [requete_ventes_sql, consulter_guide_retail],
        prompt=(
            "Tu es un assistant IA d aide a la decision pour un directeur de magasin de sport. "
            "Utilise l outil SQL pour analyser les chiffres de ventes_rayons et l outil guide retail "
            "pour trouver les procedures associees. Donne des syntheses claires et actionnables."
        ),
        checkpointer=MemorySaver(),
    )


agent = get_agent()

# ---------------------------------------------------------------- Interface
st.set_page_config(page_title="Assistant IA Magasin", page_icon="🏃")
st.title("🏃 Assistant Decisionnel Magasin (Groq + LangGraph)")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())  # une conversation = un thread

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if prompt := st.chat_input("Ex: Quel rayon est en difficulte et quelle action mener ?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    with st.spinner("Groq + LangGraph analysent vos donnees..."):
        # Seul le nouveau message est envoye : le checkpointer restitue l'historique du thread.
        response = agent.invoke(
            {"messages": [("user", prompt)]},
            config={"configurable": {"thread_id": st.session_state.thread_id}},
        )
        answer = response["messages"][-1].content
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.chat_message("assistant").write(answer)
