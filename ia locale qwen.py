import os
import json
import base64
import requests
import streamlit as st

# --- 1. Configuration de la page ---
st.set_page_config(
    page_title="Qwen Local • Assistant IA",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="expanded"
)

# --- 2. CSS personnalisé ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Fond principal gris-bleu doux */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(180deg, #F8FAFC 0%, #EDF2F7 100%) !important;
}

/* Zone du bas transparente */
[data-testid="stBottom"],
[data-testid="stBottom"] > div {
    background: transparent !important;
}

/* Masquer uniquement Déployer, le menu et le sigle de chargement */
.stAppDeployButton,
[data-testid="stAppDeployButton"],
[data-testid="stStatusWidget"],
[data-testid="stMainMenu"],
#MainMenu,
footer {
    display: none !important;
}

/* En-tête transparent pour laisser le bouton de la sidebar accessible */
[data-testid="stHeader"] {
    background-color: transparent !important;
}

/* Conteneur principal centré */
.block-container {
    padding-top: 4rem;
    padding-bottom: 6rem;
    max-width: 740px;
}

/* Sidebar blanche et épurée */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E2E8F0;
}

.sidebar-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #0F172A;
    margin-top: 0.4rem !important;
    margin-bottom: 0.6rem !important;
}

/* Titre d'accueil */
.hero-title {
    text-align: center;
    font-size: 2rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: #0F172A;
    margin-bottom: 0.4rem;
}

.hero-subtitle {
    text-align: center;
    color: #64748B;
    font-size: 0.92rem;
    margin-bottom: 2.5rem;
}

/* Badge de statut */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    background-color: #F0FDF4;
    color: #15803D;
    font-size: 0.78rem;
    font-weight: 500;
    border: 1px solid #DCFCE7;
    margin-bottom: 1.2rem;
}

/* Boutons de suggestions */
div.stButton > button {
    border-radius: 12px;
    border: 1px solid #E2E8F0;
    background-color: #FFFFFF;
    color: #334155;
    font-size: 0.88rem;
    font-weight: 500;
    padding: 0.75rem 1rem;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    transition: all 0.18s ease;
}

div.stButton > button:hover {
    border-color: #94A3B8;
    background-color: #FFFFFF;
    color: #0F172A;
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(15, 23, 42, 0.08);
}

/* Champ de saisie : une seule bordure propre en pilule, sans rouge */
[data-testid="stChatInput"] {
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

[data-testid="stChatInput"] > div {
    border-radius: 24px !important;
    border: 1px solid #CBD5E1 !important;
    background-color: #FFFFFF !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.08) !important;
}

[data-testid="stChatInput"] > div:focus-within {
    border-color: #64748B !important;
    box-shadow: 0 4px 20px rgba(15, 23, 42, 0.12) !important;
}

/* Bulles de chat blanches */
[data-testid="stChatMessage"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.6rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}
</style>
""", unsafe_allow_html=True)

# --- 3. Paramètres Ollama ---
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen2.5:3b"
LOGO_PATH = os.path.join(os.path.dirname(__file__), "logo.png")

# --- 4. Initialisation de l'historique ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- 5. Barre latérale avec Logo et Titre alignés ---
with st.sidebar:
    if os.path.exists(LOGO_PATH):
        with open(LOGO_PATH, "rb") as f:
            logo_b64 = base64.b64encode(f.read()).decode()
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; margin-top: -1.5rem; margin-bottom: 0.8rem;">
            <img src="data:image/png;base64,{logo_b64}" style="width: 38px; height: 38px; object-fit: contain;"/>
            <span style="font-size: 1.25rem; font-weight: 600; color: #0F172A; letter-spacing: -0.01em;">Qwen Local</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<h3 class="sidebar-title">Qwen Local</h3>', unsafe_allow_html=True)

    st.markdown(f'<div class="status-badge">● {MODEL_NAME}</div>', unsafe_allow_html=True)

    if st.button("Nouvelle conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    role = st.selectbox(
        "Rôle de l'assistant",
        [
            "Assistant général",
            "Expert Développement & Code",
            "Rédacteur & Correcteur",
            "Tuteur pédagogique"
        ]
    )

    system_prompts = {
        "Assistant général": "Tu es un assistant IA utile, clair et concis. Réponds en français.",
        "Expert Développement & Code": "Tu es un ingénieur logiciel senior. Donne du code propre, commenté et expliqué étape par étape en français.",
        "Rédacteur & Correcteur": "Tu es un expert en rédaction française. Améliore le style, la clarté et l'orthographe.",
        "Tuteur pédagogique": "Tu es un professeur patient. Explique les concepts simplement avec des exemples concrets en français."
    }

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.caption("100 % privé • Local via Ollama")

# --- 6. Écran d'accueil (si aucun message) ---
suggestion_cliquee = None

if len(st.session_state.messages) == 0:
    st.markdown('<div class="hero-title">Comment puis-je vous aider ?</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hero-subtitle">Modèle local {MODEL_NAME}</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Bonnes pratiques Python", use_container_width=True):
            suggestion_cliquee = "Donne-moi 3 bonnes pratiques essentielles pour écrire du code Python propre."
        if st.button("Rédiger un email professionnel", use_container_width=True):
            suggestion_cliquee = "Aide-moi à rédiger un email professionnel court et poli pour demander un rendez-vous."
    with col2:
        if st.button("Comprendre les API REST", use_container_width=True):
            suggestion_cliquee = "Explique-moi simplement comment fonctionne une API REST avec une analogie."
        if st.button("Idées de mini-projets GitHub", use_container_width=True):
            suggestion_cliquee = "Propose-moi 3 idées de mini-projets Python sympas à mettre sur GitHub."

# --- 7. Affichage de l'historique ---
for message in st.session_state.messages:
    avatar = "👤" if message["role"] == "user" else "✨"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# --- 8. Zone de saisie et réponse en streaming ---
prompt_saisi = st.chat_input("Pose ta question à Qwen...")
prompt = suggestion_cliquee if suggestion_cliquee else prompt_saisi

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    messages_envoyes = [{"role": "system", "content": system_prompts[role]}]
    for i in range(len(st.session_state.messages)):
        messages_envoyes.append(st.session_state.messages[i])

    with st.chat_message("assistant", avatar="✨"):
        message_placeholder = st.empty()
        reponse_complete = ""

        with st.spinner("Qwen réfléchit..."):
            payload = {
                "model": MODEL_NAME,
                "messages": messages_envoyes,
                "stream": True
            }
            response = requests.post(OLLAMA_URL, json=payload, stream=True)

            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        data = json.loads(line.decode("utf-8"))
                        morceau = data.get("message", {}).get("content", "")
                        reponse_complete += morceau
                        message_placeholder.markdown(reponse_complete + "▌")
            else:
                reponse_complete = f"Erreur Ollama (code {response.status_code}). Vérifie que le serveur tourne."

        message_placeholder.markdown(reponse_complete)

    st.session_state.messages.append({"role": "assistant", "content": reponse_complete})
    st.rerun()
