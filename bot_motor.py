import os
import re
import pandas as pd
import streamlit as st  # Necesario para manejar las claves en la web
from groq import Groq
from datetime import datetime

class ChatbotNegocios:
    def __init__(self, nombre_empresa, descripcion_servicio):
        # CAMBIO CLAVE: st.secrets permite que el bot funcione en internet de forma segura
        try:
            api_key = st.secrets["GROQ_API_KEY"]
        except:
            # Si estás en tu PC local todavía, intentará buscarla en las variables de entorno
            from dotenv import load_dotenv
            load_dotenv()
            api_key = os.getenv("GROQ_API_KEY")

        self.client = Groq(api_key=api_key)
        self.nombre_empresa = nombre_empresa
        self.archivo_leads = "leads_clientes.csv"
        
        # Cargar conocimiento extra si existe
        contenido_extra = ""
        if os.path.exists("conocimiento.txt"):
            with open("conocimiento.txt", "r", encoding="utf-8") as f:
                contenido_extra = f.read()

        # REGLAS DE INTELIGENCIA Y ESTILO
        self.historial = [
            {
                "role": "system", 
                "content": (
                    f"Eres el asistente de {nombre_empresa}. {descripcion_servicio}. "
                    f"CONOCIMIENTO ADICIONAL: {contenido_extra}. "
                    "REGLAS OBLIGATORIAS: "
                    "1. Sé extremadamente breve (máximo 2 frases). "
                    "2. NO pidas datos (Nombre, Teléfono o Email) que el usuario ya haya escrito. "
                    "3. Si ya tienes los datos, agradece y despídete diciendo que un asesor contactará pronto. "
                    "4. No uses saludos en cada respuesta ni frases de relleno."
                )
            }
        ]

    def guardar_en_excel(self, texto_usuario):
        # Buscamos patrones de Email y Teléfono (España/Latam)
        email = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', texto_usuario)
        telefono = re.findall(r'\b[6789]\d{8}\b', texto_usuario)
        
        if email or telefono:
            nuevo_lead = {
                "Fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "Datos_Completos": texto_usuario,
                "Email_Detectado": email[0] if email else "No indicado",
                "Telefono_Detectado": telefono[0] if telefono else "No indicado"
            }
            
            df = pd.DataFrame([nuevo_lead])
            
            # Guardamos con punto y coma para que Excel lo abra mejor
            if not os.path.isfile(self.archivo_leads):
                df.to_csv(self.archivo_leads, index=False, encoding='utf-8-sig', sep=';')
            else:
                df.to_csv(self.archivo_leads, mode='a', index=False, header=False, encoding='utf-8-sig', sep=';')

    def responder(self, mensaje_usuario):
        self.historial.append({"role": "user", "content": mensaje_usuario})
        self.guardar_en_excel(mensaje_usuario)

        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=self.historial,
                temperature=0.1, 
            )
            respuesta = completion.choices[0].message.content
            self.historial.append({"role": "assistant", "content": respuesta})
            return respuesta
        except Exception as e:
            return f"Error de conexión: {str(e)}"