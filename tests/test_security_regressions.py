"""Comprobaciones de regresión de la aplicación corregida con datos ficticios."""

import hashlib
import io
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from app import reporte_auditoria as informes
from app.servicio import app


class ReportAuditTests(unittest.TestCase):
    def test_nombre_html_respeta_el_limite_del_archivo_de_salida(self):
        for nombre in ("a.html", "_informe.1-2.html", "a" * 246 + ".html"):
            with self.subTest(nombre=nombre):
                self.assertTrue(informes.nombre_html_valido(nombre))
        for nombre in ("", "sin-extension", ".oculto.html", "-informe.html", "a" * 247 + ".html"):
            with self.subTest(nombre=nombre):
                self.assertFalse(informes.nombre_html_valido(nombre))

    def test_catalogo_y_consulta_http(self):
        cliente = app.test_client()
        self.assertEqual(cliente.get("/").status_code, 200)
        with patch.object(informes, "buscar_reportes_cliente", return_value=[(1, "Rivera", 30.0)]):
            respuesta = cliente.get("/reportes?cliente=Rivera")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json["total_registros"], 1)
        self.assertEqual(respuesta.json["reportes"][0]["cliente"], "Rivera")

    def test_preparar_conversion_no_escribe_en_disco(self):
        cliente = app.test_client()
        with patch.object(informes, "convertir_a_pdf") as convertir:
            respuesta = cliente.get("/convertir?archivo=resumen.html")
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.json["archivo_pdf"], "resumen.html.pdf")
            self.assertTrue(respuesta.cache_control.no_store)
            self.assertEqual(cliente.get("/convertir?archivo=con%20espacios.html").status_code, 400)
            convertir.assert_not_called()

    def test_conversion_exige_token_de_la_misma_sesion(self):
        ruta = "/convertir?archivo=resumen.html"
        cliente = app.test_client()
        token = cliente.get(ruta).json["csrf_token"]
        cabecera = {"X-CSRFToken": token}
        with patch.object(informes, "convertir_a_pdf", return_value="resumen.html.pdf") as convertir:
            self.assertEqual(cliente.post(ruta).status_code, 400)
            self.assertEqual(app.test_client().post(ruta, headers=cabecera).status_code, 400)
            convertir.assert_not_called()
            respuesta = cliente.post(ruta, headers=cabecera)
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.json["archivo_pdf"], "resumen.html.pdf")
            convertir.assert_called_once_with("resumen.html")

    def test_conversion_revalida_el_nombre_al_recibir_el_post(self):
        cliente = app.test_client()
        token = cliente.get("/convertir?archivo=resumen.html").json["csrf_token"]
        with patch.object(informes.subprocess, "run") as ejecutar:
            respuesta = cliente.post("/convertir?archivo=con%20espacios.html", headers={"X-CSRFToken": token})
        self.assertEqual(respuesta.status_code, 400)
        ejecutar.assert_not_called()

    def test_busqueda_por_cliente_con_apostrofo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            base = Path(carpeta) / "reportes.db"
            with closing(sqlite3.connect(base)) as conexion:
                conexion.execute("CREATE TABLE reportes (id INTEGER, cliente TEXT, monto REAL)")
                conexion.executemany(
                    "INSERT INTO reportes VALUES (?, ?, ?)",
                    [(1, "O'Brien", 20.0), (2, "Rivera", 30.0)],
                )
                conexion.commit()

            self.assertEqual(informes.buscar_reportes_cliente("O'Brien", base), [(1, "O'Brien", 20.0)])
            self.assertEqual(informes.buscar_reportes_cliente("Cliente nuevo", base), [])

    def test_configuracion_yaml(self):
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / "servicio.yaml"
            archivo.write_text("servicio:\n  nombre: ReportAudit\n  puerto: 8080\n", encoding="utf-8")
            configuracion = informes.cargar_configuracion(archivo)
        self.assertEqual(configuracion["servicio"], {"nombre": "ReportAudit", "puerto": 8080})

    def test_notificacion_protege_los_datos_del_registro(self):
        destinatario = "cliente@example.invalid"
        mensaje = "Entrega de prueba"
        clave_ficticia = "valor de prueba"
        salida = io.StringIO()
        with patch.object(informes, "NOTIFICATION_API_KEY", clave_ficticia), redirect_stdout(salida):
            self.assertTrue(informes.notificar_cliente(destinatario, mensaje))

        registro = salida.getvalue()
        self.assertIn("configurada", registro)
        for dato_privado in (destinatario, mensaje, clave_ficticia):
            with self.subTest(dato=dato_privado):
                self.assertNotIn(dato_privado, registro)

    def test_conversion_invoca_el_programa_con_argumentos_separados(self):
        with patch.object(informes.subprocess, "run") as ejecutar:
            salida = informes.convertir_a_pdf("resumen.html")
        self.assertEqual(salida, "resumen.html.pdf")
        ejecutar.assert_called_once()
        self.assertEqual(ejecutar.call_args.args, (["wkhtmltopdf", "resumen.html", salida],))
        self.assertFalse(ejecutar.call_args.kwargs.get("shell", False))

    def test_nombre_con_espacios_no_inicia_conversion(self):
        with patch.object(informes.subprocess, "run") as ejecutar:
            with self.assertRaises(ValueError):
                informes.convertir_a_pdf("resumen anual.html")
        ejecutar.assert_not_called()

    def test_sin_conversor_se_informa_de_la_simulacion(self):
        registro = io.StringIO()
        with patch.object(informes.subprocess, "run", side_effect=FileNotFoundError), redirect_stdout(registro):
            salida = informes.convertir_a_pdf("resumen.html")
        self.assertEqual(salida, "resumen.html.pdf")
        self.assertIn("no se generó el PDF", registro.getvalue())

    def test_registro_de_password_es_verificable_con_la_sal_guardada(self):
        ejemplo = "contraseña ficticia"
        sal_hex, derivado_hex = informes.hash_password_legacy(ejemplo).split(":")
        sal = bytes.fromhex(sal_hex)
        self.assertEqual(len(sal), 16)
        esperado = hashlib.pbkdf2_hmac("sha256", ejemplo.encode("utf-8"), sal, 600_000)
        self.assertEqual(bytes.fromhex(derivado_hex), esperado)


if __name__ == "__main__":
    unittest.main()
