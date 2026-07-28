# **CHANGELOG LOGITRACK**

Aquí se documentan las diferentes fases del desarrollo del proyecto.

## **FASE 1: GENERACION DE DATOS Y MODELO RELACIONAL**

> *Fecha de realización:* 27 de Julio de 2026
> *Autor:* Carlos Andres Cifuentes Montaño

### **Added**

- Creación del archivo de configuración `data-generation/config.yaml` centralizando:
  - Semilla fija de reproducibilidad (`semilla: 42`).
  - Cobertura temporal al menos 12 meses (`2021-01-01` a `2025-12-31`).
  - Volúmenes mínimos requeridos para las 7 tablas de origen (`ope_conductores`: 500, `cli_remitentes`: 200, `geo_zonas`: 300, `tms_envios`: 2.000.000, `gps_rutas`: 100.000, `cal_destinatarios`: 300.000, `dir_novedades`: 150.000).
  - Rutas de salida independientes por formato (`./datos_salida/csv` y `./datos_salida/parquet`).
  - Diccionarios contextuales de opciones con contexto local colombiano (`nombres_operadores`, `apellidos_operadores`, `razones_sociales_clientes`, `barrios`, `ciudades`).
- Desarrollo del script `data-generation/generate_dummies.py` en Python/Pandas/NumPy para la generación reproducible de los datos de origen.
- Inyección intencional y documentada de 3 patrones anómalos para validación de pipelines posteriores:
  - Envíos con fecha de entrega real anterior a la de recepción.
  - Envíos duplicados exactos.
  - Registros con valores negativos en peso (`peso_kg`) o valor declarado (`vr_declarado`).
- Inclusión de un ~5% de valores nulos en campos no críticos de las tablas de hechos.
- Carga exitosa de archivos Parquet en OneLake (`Files/`) y promoción a tablas Delta (`Tables/`) en Microsoft Fabric (`files_dataset`).
- Adición de captura de evidencia de carga exitosa en `docs\evidencias_fase1\evidencia_carga_dataset_Fabric.png` en el SQL Analytics Endpoint de Microsoft Fabric.
- Adición de captura de evidencia de carga exitosa en `docs\evidencias_fase1\evidencia_carga_tablas_Fabric.png` mediante consulta `SELECT COUNT(*)` ejecutada en el SQL Analytics Endpoint de Microsoft Fabric.
- Diagrama Entidad-Relación en la imagen `docs\diagramas\logitrack_e-r.png` representando el modelo transaccional origen.

### **Changed**

- Optimización del script `generate_dummies.py` para mejorar el rendimiento y reducir el tiempo de ejecución.
- Ajuste de los diccionarios contextuales de opciones para incluir más variedad de datos.

## **FASE 2: Montaje de IaC (Infraestructura como Código)**
> *Fecha de realización:* 28 de Julio de 2026
> *Autor:* Carlos Andres Cifuentes Montaño

* **Aprovisionamiento con Terraform:**
  * Creación del Grupo de Recursos en Azure (`rg-logitrack-dev`).
  * Creación de Azure Key Vault (`kv-logitrack-dev-01`) para la gestión segura y centralizada de secretos.
  * Creación del Workspace dedicado en Microsoft Fabric (`LogiTrack_Workspace_DEV`) vinculado a la capacidad.
  * Creación del Lakehouse objetivo (`lh_logitrack_dev`) en Microsoft Fabric para la Arquitectura Medallion.
* **Cumplimiento de Estándares IaC:**
  * Implementación de parametrización mediante `variables.tf` y `terraform.tfvars.example`.
  * Declaración de salidas de infraestructura en `outputs.tf` (Workspace ID, Lakehouse ID, Key Vault URI).
  * Garantía de cero credenciales quemadas en código mediante integración con Azure CLI.
* **Documentación y Evidencias:**
  * Creación del `infra/README.md` con las instrucciones de despliegue y el inventario detallado de recursos.
  * Captura de evidencia del `terraform apply` exitoso guardada en `docs/evidencias_fase2/evidencia_aplicacion_recursos.png`.

## **FASE 3:**

## **FASE 4:**

## **FASE 5:**