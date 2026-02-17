import requests
from bs4 import BeautifulSoup
import re
import smtplib
from email.mime.text import MIMEText
import os

# ----------------------
# DATOS PERSONALES
# ----------------------
MATRICOLA = "525064"
GIORNO = "24"
MESE = "02"
ANNO = "1993"

BASE_URL = "https://online.unistrasi.it/"
FORM_URL = BASE_URL + "riscils.asp"
POST_URL = BASE_URL + "RisCilsEsito.asp"

# ----------------------
# EMAIL CONFIG (GMAIL)
# ----------------------
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
EMAIL_TO = "jose.galindo.consultor@gmail.com"


def enviar_correo(resultado):
    msg = MIMEText(f"🚨 El resultado CILS cambió.\n\nNuevo valor:\n{resultado}")
    msg["Subject"] = "Cambio en resultado CILS"
    msg["From"] = EMAIL_USER
    msg["To"] = EMAIL_TO

    smtp = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    smtp.starttls()
    smtp.login(EMAIL_USER, EMAIL_PASS)
    smtp.send_message(msg)
    smtp.quit()


def obtener_resultado():
    session = requests.Session()

    # 1️⃣ GET inicial
    response = session.get(FORM_URL)
    soup = BeautifulSoup(response.text, "html.parser")

    # 2️⃣ Extraer números de "Calcola X + Y"
    texto = soup.find(string=re.compile("Calcola"))
    numeros = re.findall(r"\d+", texto)

    if len(numeros) != 2:
        raise Exception("No se pudieron detectar los números de la suma")

    suma = int(numeros[0]) + int(numeros[1])

    # 3️⃣ POST
    payload = {
        "Matricola": MATRICOLA,
        "Giorno": GIORNO,
        "Mese": MESE,
        "Anno": ANNO,
        "Check": str(suma),
        "Cerca": "Cerca"
    }

    respuesta = session.post(POST_URL, data=payload)
    return respuesta.text.strip()


if __name__ == "__main__":
    resultado = obtener_resultado()
    print("Resultado actual:")
    print(resultado)

    # Aquí puedes ajustar la condición
    if "0" not in resultado:
        enviar_correo(resultado)
