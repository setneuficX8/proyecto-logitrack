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

## **FASE 3: ARQUITECTURA MEDALLÓN**
> *Fecha de realización:* 29 de Julio de 2026  
> *Autor:* Carlos Andres Cifuentes Montaño

### **Added**
- **Capa Bronze (`pipelines/01_bronze.ipynb`)**:
  - Ingesta de las 7 tablas transaccionales de origen desde accesos directos (*Shortcuts*) OneLake (`Files/dbo/`) en el Lakehouse `lh_logitrack_dev` de Microsoft Fabric.
  - Inyección obligatoria de metadatos de auditoría en cada registro: `ingestion_timestamp`, `source_system` (`FABRIC_ONELAKE_SHORTCUT`) y `batch_id` (UUID único).
  - Estrategia de particionamiento por fecha de ingesta (`ingestion_year`, `ingestion_month`, `ingestion_day`) para optimizar tablas masivas (`tms_envios`, `gps_rutas`, `cal_destinatarios`).
  - Registro automatizado de logs de ejecución y métricas de filas procesadas en la tabla Delta `bronze_ingestion_logs`.

- **Capa Silver (`pipelines/02_silver.ipynb`)**:
  - Deduplicación exacta de llaves primarias en las 7 entidades de origen.
  - Protección de datos sensibles (PII): Aplicación de enmascaramiento mediante algoritmo SHA-256 sobre `num_doc_hash` y enmascaramiento parcial de nombres de conductores (`nomb_cond_masked`, `apell_cond_masked`).
  - Creación e ingesta automatizada a la tabla centralizada de errores `tb_errores_pipeline` para aislar registros anómalos (inconsistencias temporales donde $fec\_entrega\_real < fec\_recepcion$ y montos negativos en `peso_kg` o `vr_declarado`).
  - Estandarización y limpieza de campos operacionales en `silver_cal_destinatarios`, `silver_cli_remitentes`, `silver_geo_zonas`, `silver_gps_rutas` y `silver_dir_novedades`.

- **Capa Gold (`pipelines/03_gold.ipynb`)**:
  - Modelado analítico en estrella optimizado en formato Delta Lake: tablas de dimensiones (`dim_conductores`, `dim_remitentes`, `dim_zonas`) y tablas de hechos (`fact_envios`, `fact_desempeno_conductor`, `fact_alertas_zona`, `kpi_ejecutivos_logitrack`).
  - Cálculo de métricas operacionales de envíos: tiempo real de entrega en horas, indicador binario de cumplimiento de SLA y clasificación de retrasos (*A tiempo*, *Retraso leve*, *Retraso moderado*, *Retraso crítico*, *No entregado*).
  - Algoritmo para el **Score Multidimensional de Conductor** acotado entre `[0.00, 1.00]` evaluando tasa de éxito (35%), adherencia a ruta (20%), velocidad promedio (20%), eficiencia en intentos (15%) y calificación de destinatario (10%).
  - Motor de alertas operacionales de zona cuando la tasa de fallos diaria supere en más de un 25% el promedio histórico acumulado de la zona.
  - Tabla consolidada `kpi_ejecutivos_logitrack` reflejando la métrica real del negocio (~14.28% de tasa de fallo operacional).

- **Estructura Modular del Paquete (`pipelines/`)**:
  - Creación de `pipelines/__init__.py` y módulo de funciones auxiliares reutilizables `pipelines/utils.py`.

- **Evidencias de Ejecución (`docs/evidencias_fase3/`)**:
  - Adición de capturas de evidencias de ejecución exitosa en Fabric en cada una de las supcarpetas de las capas:
    - `docs/evidencias_fase3/capa_bronze/`
    - `docs/evidencias_fase3/capa_silver/`
    - `docs/evidencias_fase3/capa_gold/`

## **FASE 4: ORQUESTACIÓN Y MONITOREO DEL PIPELINE**
> *Fecha de realización:* 29 de Julio de 2026  
> *Autor:* Carlos Andres Cifuentes Montaño

### **Added**

- **Orquestación con Microsoft Fabric**:
 - Definición declarativa exportada en `/orchestration/fabric_pipeline_definition.json`.
  - Flujo secuencial y dependencias explícitas (DAG) para la arquitectura Medallón: Bronze -> Silver -> Gold.
  - Programación automática (*Schedule Trigger*) configurada diariamente a las **02:00 AM (UTC-5 / Colombia)**.
  - Resiliencia técnica verificada en ejecución real con política de **3 reintentos automáticos (Retries)** ante fallos de capacidad.
  - Mecanismo de control de fallos con límite de tiempo (*Timeouts*) y plantilla de alertas para correo electrónico.
- **Documentación y Evidencias**:
  - Capturas de lienzo DAG, programación diaria y ejecuciones exitosas en `/docs/evidencias_fase4/`.

## **FASE 5:**