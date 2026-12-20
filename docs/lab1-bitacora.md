# ReportAudit. Bitácora del laboratorio 1

## Alcance del historial público

El primer commit público parte de la aplicación corregida por decisión del titular del repositorio. La guía docente preveía importar primero la versión vulnerable. Por tanto, las diferencias entre el original y la solución solo se acreditan con las evidencias del ensayo local. Los PR de código y dependencias de este historial deben evaluar la solución recibida y sus regresiones. Un PR de verificación no acredita que el repositorio público haya reproducido la remediación original ni recibido una actualización automática de Dependabot. [Incidencia del código](https://github.com/kneggon/reportaudit-lab/issues/5) · [Incidencia de las dependencias](https://github.com/kneggon/reportaudit-lab/issues/6)

## Resultados del ensayo del 16 de diciembre de 2026

Los recuentos proceden de los informes conservados en el paquete local del laboratorio. Cada columna compara el mismo motor antes y después de las correcciones. Una alerta puede aparecer en más de un motor.

| Herramienta | Medida | Antes | Después |
|---|---|---:|---:|
| Semgrep | Hallazgos de código | 3 | 0 |
| Grype | Coincidencias en el inventario | 13 | 0 |
| Trivy | Vulnerabilidades de las dependencias | 13 | 0 |
| pip-audit | Registros de avisos de las dependencias | 25 | 0 |
| Syft | Componentes del inventario, incluidos dos ficheros | 15 | 14 |

Se conservan los informes de [Grype antes](evidencias/grype-antes.txt), [Grype después](evidencias/grype-despues.txt), [Trivy antes](evidencias/trivy-antes.txt) y [Trivy después](evidencias/trivy-despues.txt). El guion en la columna de secretos de Trivy indica que ese control no se ejecutó. Semgrep y pip-audit se recontaron sobre los campos `results` y `dependencies[].vulns` de los JSON del ensayo.

Los inventarios de [antes](evidencias/sbom.cyclonedx.json) y [después](evidencias/sbom-despues.cyclonedx.json) se generaron con Syft 1.52.0 en formato CycloneDX 1.7. Esta edición pública sustituye las rutas absolutas del equipo de ensayo por rutas relativas y aumenta la revisión del documento a 2. Conserva los componentes y sus hashes. El SBOM que acompañe a una versión publicada deberá generarse de nuevo sobre el código de su etiqueta.

El ensayo identificó dos credenciales docentes en su historial y ocultó sus valores en el informe. Las excepciones de aquel ensayo estaban ligadas a sus propios commits. El escaneo de Gitleaks 8.30.1 sobre el primer commit público corregido devolvió cero hallazgos. El PR #21 contiene el informe correspondiente. [PR de Gitleaks](https://github.com/kneggon/reportaudit-lab/pull/21) · [Seguimiento en GitHub](https://github.com/kneggon/reportaudit-lab/issues/8)

## Controles de GitHub Actions del 19 de diciembre de 2026

| Prueba | SCA · pip-audit | Secretos · Gitleaks | Evidencia |
|---|---|---|---|
| PR #22 con las versiones corregidas, incluido Werkzeug 3.1.9 | Pasó | Pasó | [Ejecución de control](https://github.com/kneggon/reportaudit-lab/actions/runs/50554485223) |
| Borrador #27 con un manifiesto de auditoría que contiene Werkzeug 3.0.1 | Falló con código 1 | Pasó | [Ejecución del borrador](https://github.com/kneggon/reportaudit-lab/actions/runs/50554655079) · [Captura de ambos controles](evidencias/ci-sca-pr27.jpg) |

A las 23:37 UTC, pip-audit devolvió 13 filas con ocho identificadores de aviso distintos para Werkzeug 3.0.1. Una fila situó la corrección de PYSEC-2026-4312 en la versión 3.1.9. La prueba consultó el manifiesto con `--no-deps --disable-pip`. El fichero de dependencias de la aplicación conservó la versión 3.1.9. El borrador se cerró sin fusionar. [Registro de pip-audit](https://github.com/kneggon/reportaudit-lab/actions/runs/50554655079/job/155991234570) · [PR #27 cerrado](https://github.com/kneggon/reportaudit-lab/pull/27)

## Análisis del proyecto propio

El primer intento de CI pasó CodeQL y falló al autenticar el escáner de SonarQube. Se importó el proyecto público `kneggon_reportaudit-lab` de la organización `kneggon`. GitHub Actions usa OIDC para obtener tokens de 30 minutos limitados al proyecto. Esta configuración sustituye al token permanente que la guía propone para Actions y Dependabot. En el siguiente análisis, ambos trabajos pasaron y SonarQube aprobó el Quality Gate del PR #15. [Primer intento](https://github.com/kneggon/reportaudit-lab/actions/runs/50554318313) · [CI con OIDC](https://github.com/kneggon/reportaudit-lab/actions/runs/50561369502) · [Proyecto en SonarQube](https://sonarcloud.io/dashboard?id=kneggon_reportaudit-lab)

El primer análisis de `main` detectó la regla `python:S4502` en la línea 25 de `app/servicio.py`. El [PR #18](https://github.com/kneggon/reportaudit-lab/pull/18) añade protección CSRF. La consulta GET valida el nombre y devuelve un token. La conversión requiere un POST con ese token y la cookie de la misma sesión. Se verificaron el rechazo de un token ausente o de otra sesión y la ausencia de escritura en la consulta GET. El PR se apoya en el [bloqueo de versiones del #19](https://github.com/kneggon/reportaudit-lab/pull/19) y amplía el conjunto de ocho a diez distribuciones con 240 hashes. Tras el aviso de CodeQL sobre la validación del nombre, el PR sustituyó la expresión regular por una comprobación compartida del sufijo, la longitud y los caracteres permitidos. La regla pythonsecurity:S6350 llevó a separar la entrada HTML de los argumentos del conversor. La aplicación utiliza los flujos estándar, comprueba la cabecera del PDF y sustituye el archivo de salida únicamente al terminar con éxito. Las trece pruebas locales pasaron con un 96 % de cobertura conjunta de líneas y ramas. El siguiente análisis de `main` tras la fusión permitirá comprobar el cierre del aviso.

El [PR #25](https://github.com/kneggon/reportaudit-lab/pull/25) restringió los permisos del workflow de Scorecard tras la alerta `githubactions:S8234`. Los permisos globales se limitan a la lectura del contenido. El trabajo que publica la evaluación dispone de los permisos específicos de escritura en eventos de seguridad e identidad OIDC. [Análisis de la corrección](https://github.com/kneggon/reportaudit-lab/actions/runs/50593738225)

El 20 de diciembre se comprobó el hook del [PR #16](https://github.com/kneggon/reportaudit-lab/pull/16) en una copia local aislada. Semgrep 1.172.0 ejecutó 187 reglas sobre un fichero sintético de prueba, identificó un cálculo de resumen obsoleto y bloqueó el commit con código 1. El SHA antes y después fue `225e6ad2aeccbc980bfa6cf0096b28ecbdf36de2`. La prueba positiva usó el mismo hook sobre la aplicación del commit `79f53c4` del PR #18. Con la configuración de Git aislada, `pre-commit run semgrep --all-files --verbose` ejecutó 188 reglas de `p/python` y `p/secrets` sobre tres ficheros, sin hallazgos y con código 0.

## Comprobación independiente en Windows

El 19 de diciembre se comprobaron las ocho versiones fijadas en el entorno de Python. La consulta de las ocho versiones en PyPI devolvió cero avisos activos en esa fecha. El cliente de pruebas de Flask y una base SQLite temporal permitieron comprobar la aplicación sin exponerla a la red.

| Comprobación | Resultado observado |
|---|---|
| Inicio | HTTP 200 y catálogo de rutas en JSON. |
| Cliente con dos registros | La consulta devolvió dos. |
| Cliente con apóstrofo | La consulta devolvió un registro. |
| Cliente ausente | La respuesta indicó cero registros. |
| Nombre HTML con espacios | HTTP 400. |
| Conversor ausente | HTTP 200 con una ruta, sin crear el PDF. La práctica simula la conversión cuando falta el binario. |
| Registro de notificaciones | Se omitieron el destinatario y el contenido del mensaje de prueba. |
| Formato de contraseña | Se obtuvieron dos campos para la sal y el derivado. |

## Respuestas de comprobación

1. **Entorno.** El ensayo guardado se ejecutó en Linux. Las ocho comprobaciones independientes se ejecutaron en Windows con Python y SQLite. La ejecución de GitHub Actions corresponde al historial remoto.
2. **Dependencias.** Flask y PyYAML se declaran de forma directa. El fichero de versiones también fija dependencias transitivas como Werkzeug y Jinja2.
3. **Datos externos.** El nombre del cliente entra por HTTP y termina en una consulta a SQLite. La función pasa el dato por separado al controlador de la base.
4. **Apóstrofo.** Un nombre legítimo con apóstrofo devolvió el registro esperado. Esta prueba cubre la conservación de datos y el comportamiento de la consulta.
5. **Control previo al commit.** Semgrep puede interrumpir un commit local antes de que llegue a GitHub. La ejecución en CI aporta otra comprobación disponible para el revisor.
6. **Cobertura.** Semgrep examina el código. Grype, Trivy y pip-audit contrastan componentes o versiones con avisos conocidos. Sus recuentos dependen del alcance y de sus bases de datos.
7. **Separación de cambios.** La consulta parametrizada modifica el comportamiento de la aplicación. La actualización del fichero de versiones modifica el entorno que la ejecuta. Cada cambio requiere pruebas distintas.
8. **Credenciales.** Retirar un valor del código no lo revoca en el proveedor. La copia corregida obtiene la configuración del entorno y las pruebas confirman que el mensaje y el destinatario quedan fuera del registro.
9. **VEX.** La [declaración histórica](evidencias/reportaudit.openvex.json) documenta la evaluación de CVE-2024-34069 en Werkzeug 3.0.1 para el modo de inicio del ensayo. La conclusión debe revisarse si cambian la versión o el modo de ejecución.
10. **Integridad de herramientas.** Un hash conocido permite comprobar los bytes del instalador. La confianza depende también de la procedencia de la referencia usada para compararlo.
11. **Historial.** El análisis de un árbol examina la copia actual. El análisis del historial alcanza versiones anteriores. Una excepción histórica debe señalar el hallazgo concreto del repositorio examinado.
12. **Activación de controles.** Antes de convertir un análisis en obligatorio se comprueba que existe, se ejecuta en el evento esperado y permite fusionar una corrección válida.
13. **Alerta y bloqueo.** Una alerta de Dependabot inicia la investigación. Para bloquear la fusión hay que exigir una comprobación en la protección de rama.
14. **Divulgación.** El repositorio dispone de un canal privado. El simulacro necesita la participación del compañero y evidencia de recepción y triaje. La [política](../SECURITY.md) fija los plazos.
15. **Firma.** El checksum permite detectar cambios de bytes. Una atestación verificada vincula el artefacto con la identidad del flujo que lo produjo. Las dos comprobaciones corresponden al archivo publicado.
16. **Scorecard.** La antigüedad y la actividad de un proyecto docente influyen en las medidas de mantenimiento. La interpretación queda pendiente del resultado real del repositorio.
17. **Contraste con la planificación.** El ensayo aporta inventarios, informes SCA y una declaración VEX acotada. Los controles de los PR #22 y #27 acreditan la aceptación del manifiesto corregido y el rechazo del manifiesto de prueba. Faltan las revisiones del compañero, la integración y la versión firmada del repositorio propio.

El [hito del laboratorio](https://github.com/kneggon/reportaudit-lab/milestone/1) permite seguir las 13 incidencias. El [expediente de evidencias](cra/expediente-evidencias.md) distingue entre las mediciones del ensayo y la prueba que debe producir la publicación.
