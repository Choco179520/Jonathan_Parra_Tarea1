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

- [Mantenimiento activado — entrega bloqueada por HTTP 503](https://github.com/Choco179520/Jonathan_Parra_Tarea1/actions/runs/50697964285)
- [Mantenimiento desactivado — entrega aprobada con HTTP 200](https://github.com/Choco179520/Jonathan_Parra_Tarea1/actions/runs/50696992309)

Las pruebas automatizadas verifican la respuesta esperada de `/salud`
en cada configuración. Cuando el mantenimiento está activado, HTTP 503
y estado `mantenimiento` son el resultado correcto y la prueba pasa.

La comprobación de entrega ejecuta el mismo paquete generado después
de las pruebas y exige HTTP 200 con estado `activo`. Por eso, una aplicación
puede pasar sus pruebas y quedar bloqueada para entrega durante el mantenimiento.


## Tarea 3 — Contenedores y recuperación de versiones

La ruta `/pedidos/limite` devuelve el límite de pedidos por entorno.
`LIMITE_PEDIDOS` tiene prioridad cuando se proporciona al ejecutar el contenedor.

| Versión | Límite predeterminado | Digest en GHCR | Evidencia |
| --- | --- | --- | --- |
| 1.0 | 10 pedidos | `sha256:59b664e228f93f576211ec603eb6e6cdc7e97fda4f9cba146f7f7ed9ca1d5502` | [Publicación 1.0](https://github.com/Choco179520/Jonathan_Parra_Tarea1/actions/runs/50701373221) |
| 2.0 | 20 pedidos | `sha256:a1fc0b78e6e02da91382cd57441e7fdd7b62724192308968b62b311bc366988b` | [Publicación 2.0](https://github.com/Choco179520/Jonathan_Parra_Tarea1/actions/runs/50701379291) |

| Escenario | Desarrollo, puerto 8081 | Pruebas, puerto 8082 |
| --- | --- | --- |
| Inicial | Versión 2.0, 5 pedidos configurados | Versión 2.0, 20 pedidos predeterminados |
| Después de la recuperación | Versión 2.0, 5 pedidos configurados | Versión 1.0, 10 pedidos predeterminados |

Se verificaron ambos entornos mediante solicitudes HTTP a `/pedidos/limite`.
La recuperación sustituyó únicamente el contenedor de pruebas con la imagen
1.0 ya publicada en GHCR.
## Tarea 4 — Seguridad y control operativo

Los tres escenarios usaron la imagen 2.0 de la Tarea 3 con el mismo digest
`sha256:a1fc0b78e6e02da91382cd57441e7fdd7b62724192308968b62b311bc366988b`.
Cada medición hizo 20 solicitudes, 10 a `/salud` y 10 a `/pedidos/limite`.
El control exige HTTP 200 en ambas rutas, estado `activo`, límite de 5,
hasta 1 % de errores y latencia p90 de hasta 500 ms.

| Escenario | Límite configurado | HTTP en /salud | Errores | Tasa | p90 | Resultado |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| Inicial | 5 | 200 | 0/20 | 0 % | 0,66 ms | [Aceptado](https://github.com/Choco179520/Jonathan_Parra_Tarea1/actions/runs/50703559350) |
| Problemático | 20 | 200 | 10/20 | 50 % | 0,83 ms | [Rechazado](https://github.com/Choco179520/Jonathan_Parra_Tarea1/actions/runs/50703575107) |
| Recuperado | 5 | 200 | 0/20 | 0 % | 0,84 ms | [Aceptado](https://github.com/Choco179520/Jonathan_Parra_Tarea1/actions/runs/50703580653) |

El escenario problemático falló porque las diez consultas de límite
devolvieron 20 cuando el control esperaba 5. Se recuperó el servicio
cambiando `LIMITE_PEDIDOS` de 20 a 5 con el mismo digest.

### Análisis con Trivy

Trivy 0.77.0 reportó 208 registros de vulnerabilidades para la imagen
analizada, con 51 de severidad alta, 77 media, 69 baja y 11 desconocida.
Son registros por paquete, por lo que un mismo CVE puede aparecer más de
una vez. El archivo `trivy.json` está en el artefacto `evidencia-inicial`.

Hallazgo de severidad alta reportado por Trivy: `CVE-2026-91094` en
`dpkg` versión `1.22.22`. El reporte no indicó una versión corregida
para ese paquete. Se recomienda revisar la aplicabilidad en la imagen
del portal, seguir el aviso del mantenedor de Debian y actualizar la
imagen base cuando haya un paquete corregido. Antes de promover esa
imagen, volver a ejecutar Trivy y el control operativo.
