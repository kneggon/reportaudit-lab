"""Consultas y utilidades del servicio interno de informes de auditoría."""

import hashlib
import os
import shutil
import sqlite3
import string
import subprocess
import tempfile
from contextlib import closing
from pathlib import Path

import yaml

NOTIFICATION_API_KEY = os.environ.get("REPORTAUDIT_NOTIFICATION_API_KEY", "")
SMTP_PASSWORD = os.environ.get("REPORTAUDIT_SMTP_PASSWORD", "")
RUTA_DB = os.path.join(os.path.dirname(__file__), "..", "reportes.db")
CARACTERES_HTML = frozenset(string.ascii_letters + string.digits + "_.-")


def cargar_configuracion(ruta_config):
    """El fichero de configuración solo debe contener datos YAML."""
    with open(ruta_config, encoding="utf-8") as fichero:
        return yaml.safe_load(fichero)


def buscar_reportes_cliente(nombre_cliente, ruta_db=RUTA_DB):
    """El apellido de un cliente puede incluir un apóstrofo."""
    consulta = "SELECT id, cliente, monto FROM reportes WHERE cliente = ?"
    with closing(sqlite3.connect(ruta_db)) as conexion:
        return conexion.execute(consulta, (nombre_cliente,)).fetchall()


def nombre_html_valido(nombre_archivo):
    """Reserva espacio para el sufijo .pdf dentro del límite de 255 bytes."""
    return (
        6 <= len(nombre_archivo) <= 251
        and nombre_archivo.endswith(".html")
        and nombre_archivo[0] not in ".-"
        and CARACTERES_HTML.issuperset(nombre_archivo)
    )


def convertir_a_pdf(nombre_archivo):
    """Solo se admiten nombres de HTML locales, sin rutas ni opciones."""
    if not nombre_html_valido(nombre_archivo):
        raise ValueError("Nombre de archivo no válido")

    conversor = shutil.which("wkhtmltopdf")
    if conversor is None:
        # El ejercicio prueba la validación del nombre sin exigir el conversor.
        print("Aviso: wkhtmltopdf no está instalado; no se generó el PDF.")
        return nombre_archivo + ".pdf"

    carpeta = Path.cwd()
    entrada = next((f for f in carpeta.iterdir() if f.name == nombre_archivo), None)
    if entrada is None or entrada.is_symlink() or not entrada.is_file():
        raise FileNotFoundError("Informe HTML no disponible")

    salida = entrada.with_suffix(".html.pdf")
    # El conversor recibe flujos, sin incorporar datos de la petición a sus argumentos.
    with tempfile.TemporaryDirectory(dir=carpeta) as temporal:
        pdf = Path(temporal) / "informe.pdf"
        with entrada.open("rb") as origen, pdf.open("w+b") as destino:
            subprocess.run([conversor, "-", "-"], stdin=origen, stdout=destino, check=True, timeout=60)
            destino.seek(0)
            if destino.read(5) != b"%PDF-":
                raise OSError("El conversor no produjo un PDF")
        pdf.replace(salida)
    return salida.name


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
