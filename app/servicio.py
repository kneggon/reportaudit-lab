"""
ReportAudit — servicio HTTP.

Expone la lógica de reporte_auditoria.py como una pequeña API web interna.
Se ejecuta en local con:

    python app/servicio.py

y queda escuchando en http://127.0.0.1:8080
"""

import secrets
import subprocess
from pathlib import Path

from flask import Flask, jsonify, request
from flask_wtf.csrf import CSRFProtect, generate_csrf

if __package__:
    from . import reporte_auditoria as informes
else:
    import reporte_auditoria as informes

RUTA_CONFIG = Path(__file__).with_name("config.yaml")
config = informes.cargar_configuracion(RUTA_CONFIG)

app = Flask(__name__)
# El servicio docente se ejecuta en un único proceso local.
app.secret_key = secrets.token_bytes(32)
app.config["TRUSTED_HOSTS"] = ["localhost", "127.0.0.1", "[::1]"]
CSRFProtect(app)


@app.get("/")
def inicio():
    """Describe el servicio y sus endpoints."""
    return jsonify(
        servicio=config["servicio"]["nombre"],
        entorno=config["servicio"]["entorno"],
        endpoints=["/reportes?cliente=<nombre>", "/convertir?archivo=<archivo.html>"],
    )


@app.get("/reportes")
def reportes():
    """Devuelve los reportes de un cliente en formato JSON."""
    cliente = request.args.get("cliente", "")
    filas = informes.buscar_reportes_cliente(cliente)
    return jsonify(
        cliente_solicitado=cliente,
        total_registros=len(filas),
        reportes=[{"id": f[0], "cliente": f[1], "monto": f[2]} for f in filas],
    )


@app.get("/convertir")
def preparar_conversion():
    """Valida el nombre y entrega el token de sesión sin escribir en disco."""
    archivo = request.args.get("archivo", "")
    if not informes.nombre_html_valido(archivo):
        return jsonify(error="Nombre de archivo no válido"), 400
    respuesta = jsonify(archivo_pdf=archivo + ".pdf", csrf_token=generate_csrf())
    respuesta.cache_control.no_store = True
    return respuesta


@app.post("/convertir")
def convertir():
    """Convierte a PDF un reporte HTML ya generado en el servidor."""
    archivo = request.args.get("archivo", "")
    try:
        salida = informes.convertir_a_pdf(archivo)
    except ValueError:
        return jsonify(error="Nombre de archivo no válido"), 400
    except FileNotFoundError:
        return jsonify(error="Informe HTML no disponible"), 404
    except (OSError, subprocess.SubprocessError):
        return jsonify(error="No se pudo completar la conversión"), 502
    return jsonify(archivo_pdf=salida)


if __name__ == "__main__":
    # debug=False: el depurador interactivo de Werkzeug NUNCA debe
    # activarse en un servicio accesible por otras personas.
    app.run(host="127.0.0.1", port=config["servicio"]["puerto"], debug=False)
