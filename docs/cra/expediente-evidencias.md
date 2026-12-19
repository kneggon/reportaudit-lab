# ReportAudit. Expediente de evidencias del laboratorio

Este índice relaciona los doce apartados de la práctica con los registros que permiten evaluarlos. Los documentos del ensayo acreditan las mediciones locales en su fecha. La revisión de la versión distribuida requiere los artefactos asociados a su commit y a su etiqueta.

| Apartado del laboratorio | Evidencia disponible | Verificación pendiente en la entrega |
|---|---|---|
| 1. Vulnerabilidades conocidas al publicar | [Resultados del ensayo](../lab1-bitacora.md) y [evaluación VEX histórica](../evidencias/reportaudit.openvex.json). | Revisar los avisos y resultados de seguridad sobre la versión a publicar. |
| 2. Configuración inicial segura | [Servicio](../../app/servicio.py) con dirección local y depuración desactivada. | Comprobar la configuración del artefacto entregado. |
| 3. Acceso a datos | [Consulta parametrizada](../../app/reporte_auditoria.py) y prueba del nombre con apóstrofo en la bitácora. | El resultado verifica la consulta. La autorización de usuarios necesitaría evidencia independiente. |
| 4. Inventario de componentes | [Inventario histórico corregido](../evidencias/sbom-despues.cyclonedx.json) y [versiones fijadas](../../requirements.txt). | Generar y verificar el SBOM de la etiqueta. |
| 5. Subsanación | [Incidencia de remediación](https://github.com/kneggon/reportaudit-lab/issues/5) y [seguimiento de dependencias](https://github.com/kneggon/reportaudit-lab/issues/6). | Registrar PR, revisiones y cierres efectivos. Las mejoras del ensayo preceden a la importación corregida. |
| 6. Pruebas y revisión | [Pruebas locales](../lab1-bitacora.md) y [objetivo de controles obligatorios](https://github.com/kneggon/reportaudit-lab/issues/9). | Vincular los resultados de CI, las revisiones del compañero y la protección efectiva. |
| 7. Información sobre correcciones | [Informes de Grype](../evidencias/grype-despues.txt) y [Trivy](../evidencias/trivy-despues.txt) tras el ensayo. | Incorporar las notas de la versión realmente distribuida. |
| 8. Divulgación coordinada | [Política del proyecto](../../SECURITY.md) y [seguimiento del simulacro](https://github.com/kneggon/reportaudit-lab/issues/10). | Guardar el resultado del ejercicio con el compañero sin difundir los detalles privados. |
| 9. Contacto de seguridad | [Formulario privado de GitHub](https://github.com/kneggon/reportaudit-lab/security/advisories/new). | Documentar la recepción y el triaje de una comunicación de prueba. |
| 10. Distribución segura | [Seguimiento de v1.0.0](https://github.com/kneggon/reportaudit-lab/issues/11). | Identificar el commit, la ejecución, el paquete, el SBOM, las sumas y ambas atestaciones. Verificar los archivos descargados. |
| 11. Período de soporte | [Calendario en SECURITY.md](../../SECURITY.md) con fin previsto el 31 de diciembre de 2031 para una publicación inicial en diciembre de 2026. | Contrastar la fecha definitiva de publicación con la duración anunciada. |
| 12. Trazabilidad de las revisiones | [Hito con las 13 incidencias](https://github.com/kneggon/reportaudit-lab/milestone/1). | Asociar cada cambio a su PR propio, revisión, ejecución de CI y resultado efectivo. |

Las aprobaciones emitidas por Kilian en el repositorio de su compañero pertenecen al trabajo de revisión entre pares. El cierre de las incidencias de este repositorio exige evidencias del historial de ReportAudit de Kilian.
