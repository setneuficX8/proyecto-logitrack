# Obtener información del cliente actual de Azure (Tenant ID)
data "azurerm_client_config" "current" {}

# 1. Grupo de Recursos de Azure
resource "azurerm_resource_group" "rg" {
  name     = "rg-${var.prefix}-${var.environment}"
  location = var.location
}

# 2. Azure Key Vault con sufijo único para evitar bloqueos por soft-delete
resource "azurerm_key_vault" "kv" {
  name                        = "kv-${var.prefix}-${var.environment}-01" # <-- Se añade -01 como renombramiento porque dio error
  location                    = azurerm_resource_group.rg.location
  resource_group_name         = azurerm_resource_group.rg.name
  enabled_for_disk_encryption = true
  tenant_id                   = data.azurerm_client_config.current.tenant_id
  soft_delete_retention_days  = 7
  purge_protection_enabled    = false

  sku_name = "standard"
}

# 3. Workspace de Microsoft Fabric
resource "fabric_workspace" "workspace" {
  display_name = "${var.fabric_workspace_display_name}_${upper(var.environment)}"
  description  = "Workspace para la solucion end-to-end de LogiTrack (${var.environment})"
  capacity_id  = var.fabric_capacity_id != "" ? var.fabric_capacity_id : null
}

# 4. Lakehouse de Microsoft Fabric (Arquitectura Medallion)
resource "fabric_lakehouse" "lakehouse" {
  workspace_id = fabric_workspace.workspace.id
  display_name = "lh_${var.prefix}_${var.environment}"
  description  = "Lakehouse objetivo para alojar las capas Bronze, Silver y Gold"
}
