# Sección de Infraestructura como Código (IaC)

Este directorio contiene las definiciones declarativas en **Terraform** para aprovisionar los recursos de soporte en **Azure** y los artefactos principales en **Microsoft Fabric**.

---

## 1. Inventario y Mapeo de Recursos

| Recurso | Nombre en Código | Tipo de Recurso / Proveedor | Región / Ubicación | Propósito en la Solución |
|---|---|---|---|---|
| **Grupo de Recursos** | `azurerm_resource_group.rg` | `azurerm_resource_group` | East US (`eastus`) | Contenedor lógico principal para organizar y gestionar el ciclo de vida de los servicios de Azure. |
| **Azure Key Vault** | `azurerm_key_vault.kv` | `azurerm_key_vault` | East US (`eastus`) | Almacenamiento seguro de secretos, cadenas de conexión y credenciales, garantizando cero credenciales expuestas en código. |
| **Fabric Workspace** | `fabric_workspace.workspace` | `fabric_workspace` | Tenant Global | Espacio de trabajo dedicado en Microsoft Fabric para orquestar los pipelines, datasets y notebooks de LogiTrack. |
| **Fabric Lakehouse** | `fabric_lakehouse.lakehouse` | `fabric_lakehouse` | Fabric Capacity | Almacenamiento unificado en OneLake estructurado para albergar las capas Bronze, Silver y Gold de la Arquitectura Medallion. |

---

## 2. Cumplimiento de Estándares Obligatorios

1. **Cero Credenciales en Código:** Las claves y tokens sensibles son gestionados dinámicamente mediante Azure Key Vault y la sesión activa de Azure CLI / Service Principal.
2. **Parametrización Completa:** Toda la configuración utiliza variables declaradas en `variables.tf` consumidas desde `terraform.tfvars`.
3. **Backend Remoto:** Configurado/Preparado para almacenar el estado en Azure Blob Storage (fuera del repositorio Git).
4. **Soporte Multi-Entorno y Outputs:** Preparado para despliegues independientes (`dev`, `prod`) exponiendo los IDs y URIs mediante `outputs.tf`.

---

## 3. Instrucciones de Despliegue

### Requisitos Previos
* Terraform `>= 1.5.0` instalado.
* Azure CLI autenticado (`az login`).
* Capacidad de Fabric activa (Trial o F-SKU) asignada en `terraform.tfvars`.

### Pasos para Ejecutar

1. **Inicializar Terraform:**
   ```bash
   cd infra
   terraform init
   ```
2. **Validar la sintaxis:**
   ```bash
   terraform validate
   ```
3. **Simular el plan:**
   ```bash
   terraform plan
   ```
4. **Ejecución y aplicación de la infraestructura:**
   ```bash
   terraform apply
   ```