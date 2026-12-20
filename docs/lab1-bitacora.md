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

## Matriz de detección de los seis hallazgos

El ensayo del 16 de diciembre permite comparar la revisión manual, las reglas de Semgrep y el examen del historial con Gitleaks. Para los demás motores se indica qué se llegó a medir sobre el original.

| ID | Hallazgo en el código docente | Manual | IDE local | IDE conectado | SonarQube Cloud | CodeQL | Semgrep | Trivy | Gitleaks |
|---|---|---|---|---|---|---|---|---|---|
| H1 | Consulta por cliente, líneas 41 y 42 | Sí | SM | SM | SM | SM | Sin alerta | NA | NA |
| H2 | Conversión mediante intérprete de comandos, líneas 50 y 51 | Sí | SM | SM | SM | SM | Sin alerta | NA | NA |
| H3 | Carga de YAML, línea 33 | Sí | SM | SM | SM | SM | 1 alerta | NA | NA |
| H4 | Hash de contraseña, línea 57 | Sí | SM | SM | SM | SM | 2 alertas | NA | NA |
| H5 | Clave de notificaciones, línea 21 | Sí | SM | SM | SM | SM | Sin alerta | SM | Sí |
| H6 | Contraseña SMTP, línea 22 | Sí | SM | SM | SM | SM | Sin alerta | SM | Sí |

**SM** indica que falta una medición comparable del código original. **NA** indica que el hallazgo queda fuera del alcance del control aplicado. La columna de secretos de Trivy figura como «-» en el [informe inicial](evidencias/trivy-antes.txt). Ese signo significa que el control no se ejecutó. No permite concluir que el código careciera de secretos.

Semgrep señaló H3 con `avoid-pyyaml-load` y H4 con `insecure-hash-algorithm-md5` y `md5-used-as-password`. Las tres alertas corresponden a dos hallazgos distintos. La regla específica de Gitleaks identificó las dos credenciales en el historial del ensayo. La inspección manual también relacionó las entradas HTTP con los usos que Semgrep no señaló.

El código publicado ya incorporaba las primeras correcciones. Los resultados remotos de SonarQube y CodeQL corresponden a esa base y a sus PR. El aviso de CodeQL sobre la expresión regular del nombre de archivo y el de SonarQube sobre CSRF se siguen por separado en el [PR #18](https://github.com/kneggon/reportaudit-lab/pull/18).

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

## Seguimiento de los apartados O a T

| Apartado | Resultado del 20 de diciembre de 2026 | Cómo comprobarlo |
|---|---|---|
| O. Secretos | Gitleaks examinó 32 commits sin hallazgos en la integración local del 20 de diciembre, antes del ajuste documental. La cifra corresponde al historial corregido y a sus ramas de trabajo. | [Configuración e informe del PR #21](https://github.com/kneggon/reportaudit-lab/pull/21). |
| P. Controles de CI | La rama protegida exige CodeQL, SonarQube Cloud, pip-audit y Gitleaks. La prueba negativa se cerró sin fusionar. | [Protección de main](https://api.github.com/repos/kneggon/reportaudit-lab/branches/main) y [trabajo de SCA rechazado](https://github.com/kneggon/reportaudit-lab/actions/runs/50554655079/job/155991234570). |
| Q. Divulgación | Se completaron la recepción y el triaje en ambos sentidos. Los borradores y sus capturas se reservan al evaluador. | [Política propuesta](https://github.com/kneggon/reportaudit-lab/blob/22246d96cdbd844072dff6c2d020afbad8294b96/SECURITY.md) y [seguimiento del ejercicio](https://github.com/kneggon/reportaudit-lab/issues/10). |
| R. Distribución | Se verificó la configuración del flujo. La comprobación de la entrega exige la etiqueta, sus cinco adjuntos y el rechazo de una copia alterada por discrepancia de huella. | [Flujo de publicación](https://github.com/kneggon/reportaudit-lab/pull/24) y [seguimiento de la versión](https://github.com/kneggon/reportaudit-lab/issues/11). |
| S. Madurez | OpenSSF Scorecard CLI 5.7.0 midió 2,7/10 sobre la base inicial y 5,6/10 tras el #15. La segunda medición precede a la publicación. | [Commit inicial](https://github.com/kneggon/reportaudit-lab/commit/c51bfeda1a6e701f02ddf20d304c4e4181011ce0) y [commit integrado](https://github.com/kneggon/reportaudit-lab/commit/020690d334a2b0cd0e6e3f9268aa5329e158dd88). |
| T. Trazabilidad | Se relacionaron los doce apartados con las pruebas, el alcance de cada una y su forma de verificación. | [Expediente del PR #26](https://github.com/kneggon/reportaudit-lab/pull/26). |

La aplicación del [PR #18](https://github.com/kneggon/reportaudit-lab/pull/18) conserva las ocho distribuciones iniciales y añade Flask-WTF y WTForms. La integración pasó trece pruebas con un 96 % de cobertura global de líneas y ramas. En otra comprobación, wkhtmltopdf 0.12.6 produjo una página con el texto de control. El POST sin token y el de otra sesión devolvieron 400. La petición con la cookie y el token de la misma sesión devolvió 200.

### Lectura de la medición provisional de Scorecard

| Control | Puntos sobre 10 | Interpretación en 020690d |
|---|---:|---|
| Branch-Protection | 4 | La rama exige una revisión y cuatro controles. Conviene revisar las recomendaciones concretas antes de cambiar la regla. |
| Code-Review | 5 | La importación inicial y el primer cambio revisado quedaron en el historial. |
| Dependency-Update-Tool | 0 | La configuración de Dependabot se propuso en el [PR #17](https://github.com/kneggon/reportaudit-lab/pull/17). |
| Security-Policy | 0 | La política se propuso en el [PR #23](https://github.com/kneggon/reportaudit-lab/pull/23). |
| Maintained | 0 | La ventana de actividad de 90 días supera la antigüedad del proyecto. |

Packaging y Signed-Releases aparecieron sin datos. El valor técnico −1 representa una comprobación sin puntuación. La medición final debe identificar el commit y la fecha usados tras la publicación.

### Inventario de la integración previa a la publicación

El 20 de diciembre se comparó el [manifiesto de diez distribuciones](https://github.com/kneggon/reportaudit-lab/blob/1ed145fa13105864aa4e54b20e7c9f2bbca52505/requirements.txt) con dos mediciones. Trivy 0.77.0 identificó las diez versiones y devolvió cero avisos de dependencias. Se utilizó el modo de análisis de vulnerabilidades de paquetes.

Syft 1.58.0 generó un inventario CycloneDX 1.7 sobre el árbol integrado antes de estas correcciones documentales. Contenía 35 componentes. Se encontraron las diez distribuciones del servicio, la herramienta de pruebas coverage 7.18.0, dieciocho referencias a acciones de GitHub y seis archivos. Grype 0.124.0 contrastó ese inventario con la base del 20 de diciembre y devolvió cero coincidencias. La versión distribuida requiere un inventario propio y una comprobación de sus atestaciones.

## Respuestas de comprobación

1. **Entorno.** El ensayo guardado se ejecutó en Linux. Las ocho comprobaciones independientes se ejecutaron en Windows con Python y SQLite. La ejecución de GitHub Actions corresponde al historial remoto.
2. **Dependencias.** El manifiesto de entrada de la base tenía Flask y PyYAML. La integración añade Flask-WTF para la protección CSRF. Las versiones fijadas incluyen también las dependencias transitivas.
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
14. **Divulgación.** En el simulacro se aceptaron los informes como borradores en ambos proyectos y se acusó recibo por el canal privado. La [política propuesta](https://github.com/kneggon/reportaudit-lab/blob/22246d96cdbd844072dff6c2d020afbad8294b96/SECURITY.md) prevé un acuse en tres días laborables y una evaluación inicial en diez.
15. **Firma.** El checksum permite detectar cambios de bytes. Una atestación verificada vincula el artefacto con la identidad del flujo que lo produjo. Las dos comprobaciones corresponden al archivo publicado.
16. **Scorecard.** La puntuación provisional pasó de 2,7 a 5,6 sobre 10 tras integrar el #15. La CI ya era visible y el proyecto tenía menos de 90 días. La medición posterior a la versión permitirá contrastar la política, la gestión de dependencias y las firmas.
17. **Contraste con la planificación.** Los PR #22 y #27 permiten comparar un manifiesto aceptado y otro rechazado. La verificación de la integración local cubre las diez versiones fijadas. Para cerrar la práctica hay que contrastar el commit publicado, sus atestaciones y las revisiones vigentes con las evidencias del expediente.

El [hito del laboratorio](https://github.com/kneggon/reportaudit-lab/milestone/1) permite seguir las 13 incidencias. El [expediente de evidencias del PR #26](https://github.com/kneggon/reportaudit-lab/pull/26) distingue entre las mediciones del ensayo y la prueba que debe producir la publicación.
