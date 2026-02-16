# -*- coding: utf-8 -*-
import streamlit as st
import fitz, os, re, asyncio, edge_tts
from io import BytesIO

# Configuracion de la pagina para moviles
st.set_page_config(page_title="PDF Audio App", page_icon="🎧")

st.title("🎧 PDF a Audiolibro Humano")
st.markdown("Sube tu PDF para escucharlo en el auto mientras manejas.")

# --- Controles de la App ---
archivo_subido = st.file_uploader("Selecciona tu PDF", type="pdf")

col1, col2 = st.columns(2)
with col1:
    voz = st.selectbox("Voz", ["es-ES-AlvaroNeural", "es-ES-ElviraNeural"])
with col2:
    velocidad = st.select_slider("Velocidad", 
                                 options=["Lento (-10%)", "Normal", "Rapido (+25%)"], 
                                 value="Normal")

def limpiar_texto(t):
    # Elimina basura digital para una lectura humana
    t = re.sub(r'https?://\S+|www\.\S+', '', t) # No leer URLs
    t = re.sub(r'\{.*?\}|\[.*?\]', '', t)       # No leer codigos
    t = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', t) # Unir palabras cortadas
    return re.sub(r'\s+', ' ', t).strip()

def obtener_rate(v):
    mapa = {"Lento (-10%)": "-10%", "Normal": "+0%", "Rapido (+25%)": "+25%"}
    return mapa[v]

async def generar_audio_web(txt, voz, rate):
    # Genera el flujo de audio desde la API de Microsoft Edge
    communicate = edge_tts.Communicate(txt[:50000], voz, rate=rate)
    audio_data = b""
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data += chunk["data"]
    return audio_data

if archivo_subido is not None:
    if st.button("Convertir a Audio"):
        with st.spinner("Procesando libro... Esto puede tardar un minuto."):
            try:
                # Extraer texto del PDF
                doc = fitz.open(stream=archivo_subido.read(), filetype="pdf")
                texto_full = ""
                for page in doc:
                    texto_full += page.get_text()
                
                # Limpiar y preparar
                texto_listo = limpiar_texto(texto_full)
                rate_val = obtener_rate(velocidad)
                
                # Generar el MP3
                audio_mp3 = asyncio.run(generar_audio_web(texto_listo, voz, rate_val))
                
                # Mostrar resultados
                st.audio(audio_mp3, format="audio/mp3")
                st.download_button(label="Descargar MP3 para el Carro",
                                   data=audio_mp3,
                                   file_name="mi_audiolibro.mp3",
                                   mime="audio/mp3")
                st.success("Proceso completado. Ya puedes descargar el audio.")
            except Exception as e:
                st.error("Ocurrio un error: " + str(e))