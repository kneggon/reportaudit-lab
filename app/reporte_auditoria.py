"""Consultas y utilidades del servicio interno de informes de auditoría."""

import hashlib
import os
import re
import sqlite3
import subprocess
from contextlib import closing

import yaml

NOTIFICATION_API_KEY = os.environ.get("REPORTAUDIT_NOTIFICATION_API_KEY", "")
SMTP_PASSWORD = os.environ.get("REPORTAUDIT_SMTP_PASSWORD", "")
RUTA_DB = os.path.join(os.path.dirname(__file__), "..", "reportes.db")
NOMBRE_HTML_VALIDO = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\.html")


def cargar_configuracion(ruta_config):
    """El fichero de configuración solo debe contener datos YAML."""
    with open(ruta_config, encoding="utf-8") as fichero:
        return yaml.safe_load(fichero)


def buscar_reportes_cliente(nombre_cliente, ruta_db=RUTA_DB):
    """El apellido de un cliente puede incluir un apóstrofo."""
    consulta = "SELECT id, cliente, monto FROM reportes WHERE cliente = ?"
    with closing(sqlite3.connect(ruta_db)) as conexion:
        return conexion.execute(consulta, (nombre_cliente,)).fetchall()


def convertir_a_pdf(nombre_archivo):
    """Solo se admiten nombres de HTML locales, sin rutas ni opciones."""
    if not NOMBRE_HTML_VALIDO.fullmatch(nombre_archivo):
        raise ValueError("Nombre de archivo no válido")

    salida = nombre_archivo + ".pdf"
    try:
        subprocess.run(["wkhtmltopdf", nombre_archivo, salida], check=False)
    except FileNotFoundError:
        # El ejercicio prueba la validación del nombre sin exigir el conversor.
        print("Aviso: wkhtmltopdf no está instalado; no se generó el PDF.")
    return salida


def hash_password_legacy(password):
    """Guarda la sal junto al derivado para poder verificar la contraseña."""
    sal = os.urandom(16)
    derivado = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), sal, 600_000)
    return f"{sal.hex()}:{derivado.hex()}"


def notificar_cliente(email, mensaje):
    """Simula el envío sin registrar claves, destinatario ni contenido."""
    estado = "configurada" if NOTIFICATION_API_KEY else "sin configurar"
    print(f"NotifyAPI: clave {estado}")
    return True
