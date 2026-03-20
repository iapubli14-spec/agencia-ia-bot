import streamlit as st
from bot_motor import ChatbotNegocios
import os

# Configuración de pestaña
st.set_page_config(page_title="IA Publi - Asistente", page_icon="🤖")

# --- ESTILO FORZADO AZUL REY ---
st.markdown("""
    <style>
    /* Color de fondo de la barra lateral */
    [data-testid="stSidebar"] {
        background-color: #002366 !important;
    }
    /* Texto de la barra lateral en blanco */
    [data-testid="stSidebar"] .stText, [data-testid="stSidebar"] label, [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2 {
        color: white !important;
    }
    /* Botón Reiniciar con Azul Rey brillante */
    .stButton>button {
        background-color: #4169E1 !important;
        color: white !important;
        border: 2px solid white !important;
        font-weight: bold !important;
    }
    /* Títulos principales */
    h1 {
        color: #002366 !important;
    }
    </style>
    """, unsafe_allow_html=True)

# --- CARGAR LOGO LOCAL O URL ---
logo_path = "logo_ia.png"
if os.path.exists(logo_path):
    logo_final = logo_path
else:
    # Si no tienes el archivo aún, usamos este de respaldo que suele cargar bien
    logo_final = "https://cdn-icons-png.flaticon.com/512/4712/4712035.png"

# --- CABECERA ---
col1, col2 = st.columns([1, 4])
with col1:
    st.image(logo_final, width=100)
with col2:
    st.title("IA Publi: Asistente Pro")

# --- SIDEBAR ---
with st.sidebar:
    st.image(logo_final, width=150)
    st.header("Configuración")
    nombre_emp = st.text_input("Empresa", value="IA Publi")
    desc = st.text_area("Descripción", value="Agencia de automatización e IA.")
    
    if st.button("🔄 Reiniciar Conversación"):
        st.session_state.chatbot = ChatbotNegocios(nombre_emp, desc)
        st.session_state.messages = [{"role": "assistant", "content": "¡Hola! Soy el asistente de IA Publi. ¿En qué puedo ayudarte?"}]
        st.rerun()

# --- LÓGICA DEL CHAT ---
if "messages" not in st.session_state:
    st.session_state.chatbot = ChatbotNegocios(nombre_emp, desc)
    st.session_state.messages = [{"role": "assistant", "content": "¡Hola! Bienvenido a **IA Publi**. ¿Cómo puedo ayudarte a automatizar tu empresa hoy?"}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Escribe aquí..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        respuesta = st.session_state.chatbot.responder(prompt)
        st.markdown(respuesta)
        st.session_state.messages.append({"role": "assistant", "content": respuesta})