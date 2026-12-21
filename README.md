# ReportAudit

Laboratorio 1 de Calidad de Software, UCAM. Este servicio local de ejemplo permite consultar informes por cliente y validar el nombre de un informe HTML para su conversión a PDF. Utiliza datos ficticios.

## Primer commit de la entrega

Kilian Negrín González autorizó publicar la base corregida el 19 de diciembre de 2026. Esto difiere del enunciado, que pide comenzar por una importación de la aplicación docente vulnerable. El análisis del estado inicial se realizó en un ensayo local anterior. Sus resultados se identifican como tales en las evidencias del laboratorio.

El primer commit público ya contiene las consultas parametrizadas, la carga segura de YAML, la lectura de la configuración sensible desde el entorno y las dependencias corregidas. Las revisiones posteriores aportan pruebas y controles sobre esa base. La aceptación académica de esta variante corresponde al docente. La preparación y las comprobaciones contaron con asistencia de Codex.

## Ejecución local con Python 3.12

Desde la raíz del proyecto, en Linux o macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/inicializar_db.py
python app/servicio.py
```

En Windows, crea el entorno con `py -3.12 -m venv .venv` y actívalo en PowerShell con `.\.venv\Scripts\Activate.ps1`. El inicializador recrea la base SQLite de ejemplo. El servicio escucha en `http://127.0.0.1:8080`. La ruta `/reportes?cliente=acme_corp` devuelve dos registros del juego de datos.

## Conversión protegida

La consulta `GET /convertir?archivo=resumen.html` valida el nombre del archivo y devuelve la ruta prevista y un `csrf_token`. La conversión se inicia con `POST` a la misma URL, conservando la cookie de sesión y enviando el token en la cabecera `X-CSRFToken`. Si se reinicia el proceso local, hay que obtener una nueva sesión.

El ejercicio admite la simulación cuando falta `wkhtmltopdf`. En ese caso el POST puede responder HTTP 200 y devolver un nombre de salida sin crear un PDF. Para acreditar una conversión real hace falta comprobar el archivo generado.

## Seguimiento

Las incidencias del laboratorio y los PR asociados se pueden consultar en el [hito Lab 1](https://github.com/kneggon/reportaudit-lab/milestone/1).
