# Semana 1 — Infraestructura reproducible con Bicep

Ejemplo didáctico original de apoyo a los **tres materiales propios** y la **Tarea 1** de la asignatura *Automatización y Entrega Continua en la Nube*. Mantiene el código en GitHub gratuito y utiliza **exclusivamente el entorno autorizado del laboratorio AZ-400** para operaciones de Azure.

## Estructura

- `main.bicep`: parámetros, validación de entornos, nombre estable, etiquetas y módulo reutilizable.
- `modules/storage.bicep`: cuenta StorageV2 de ejemplo con HTTPS y TLS mínimo.
- `params/dev.bicepparam` y `params/test.bicepparam`: dos configuraciones de entorno.

## Prerrequisitos

1. Git y cuenta gratuita GitHub para versionar el código.
2. VS Code con extensión Bicep y Azure CLI con Bicep habilitado (o las herramientas disponibles en el laboratorio).
3. Acceso **asignado por la UDLA** al laboratorio AZ-400 «Deployments using Azure Bicep templates». Los estudiantes no necesitan una suscripción personal.

## Comprobación local (sin crear recursos)

```bash
az bicep version
az bicep build --file main.bicep
az bicep lint --file main.bicep
az bicep build-params --file params/dev.bicepparam
```

> `build` y `lint` son comprobaciones locales. No prueban permisos ni existencia del grupo de recursos.

## Comprobación y ejecución en laboratorio autorizado

Reemplazar **`<RG_LAB>`** por el grupo de recursos asignado. Ejecutar solo cuando el laboratorio esté disponible y según sus instrucciones.

```bash
az account show --output table
az deployment group validate --resource-group <RG_LAB> --parameters params/dev.bicepparam
az deployment group what-if --resource-group <RG_LAB> --parameters params/dev.bicepparam
az deployment group create --resource-group <RG_LAB> --parameters params/dev.bicepparam
```

Para pruebas repetir con `params/test.bicepparam`, únicamente si el entorno de laboratorio lo permite. Guardar evidencias de compilación, linter, `what-if`, despliegue y nombre final del recurso. Repetir `what-if` para observar si existen cambios previstos.

**Precauciones:** `what-if` presenta una predicción y puede generar falsos positivos; no sustituye la validación final. El despliegue consume recursos del laboratorio. Eliminar recursos **solo** siguiendo la política/instrucciones del laboratorio, nunca borrar el grupo de recursos completo sin autorización.

## Referencias

- Qué es Bicep: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/overview
- Módulos: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/modules
- Parámetros: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/parameter-files
- CLI: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/bicep-cli
- What-if: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/deploy-what-if


# Comercial Andina — Tarea 1

La plantilla Bicep crea un contenedor privado de Azure Blob Storage
y habilita la eliminación temporal de blobs con retención por entorno.
La cuenta exige HTTPS y TLS 1.2 y tiene deshabilitado el acceso anónimo.

| Entorno | Retención inicial | Retención final |
| --- | --- | --- |
| dev | 7 días | 7 días |
| test | 14 días | 30 días |

## Resultados

- Compilación y linter de Bicep ejecutados correctamente.
- La comparación del Snapshot detectó el cambio de 14 a 30 días en test.
- El Snapshot de dev validó antes y después de actualizar la referencia de test.
- Ambos Snapshots validaron correctamente en la versión final.

[Video de evidencia](https://udlaec-my.sharepoint.com/:v:/g/personal/jonathan_parra_socasi_udla_edu_ec/IQA2OuRM5KGhRoX_KEfgQyLyAV-zntkwfWmInvdRou2e3eQ?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=5Mp74y)


## Tarea 2 — Modo de mantenimiento

La base del workflow es la rama [feature/calidad-aplicacion](https://github.com/diablohuma/comercial_andina/tree/c91ca326be5d1d02b1ed514f2b1549dc6ee049c8)
del proyecto de clase. La comprobación de salud se ejecuta en
`preparar_artefacto`, después de verificar el paquete de la aplicación y
antes de publicar la entrega. La infraestructura conserva la retención
final de la Tarea 1, con 7 días en dev y 30 días en test.

La ruta `/salud` del portal de pedidos devuelve HTTP 200 y estado
`activo` cuando `MAINTENANCE_MODE` es `false` o no está definida.
Cuando la variable es `true`, devuelve HTTP 503 y estado `mantenimiento`.

El pipeline ejecuta las pruebas y genera `portal-pedidos.tgz`.
En un job posterior descarga ese mismo artefacto, comprueba su
integridad, ejecuta el portal y verifica la respuesta de `/salud`.

| Escenario | Resultado | Ejecución |
| --- | --- | --- |
| Mantenimiento activado | Pruebas correctas y entrega bloqueada por HTTP 503 | [Ver ejecución](URL_EJECUCION_503) |
| Mantenimiento desactivado | Pipeline satisfactorio con HTTP 200 y estado activo | [Ver ejecución](URL_EJECUCION_200) |

Las pruebas automatizadas comprueban que el portal responda según
su configuración. Por eso, en modo mantenimiento, devolver HTTP 503
hace que la prueba pase. La comprobación de entrega exige que el
portal esté disponible y solo autoriza el artefacto si `/salud`
devuelve HTTP 200 y estado `activo`.
