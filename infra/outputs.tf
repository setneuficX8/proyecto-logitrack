output "resource_group_name" {
  value       = azurerm_resource_group.rg.name
  description = "Nombre del Grupo de Recursos de Azure"
}

output "key_vault_uri" {
  value       = azurerm_key_vault.kv.vault_uri
  description = "URI del Azure Key Vault para consultar secretos dinamicamente"
}

output "fabric_workspace_id" {
  value       = fabric_workspace.workspace.id
  description = "ID único del Workspace de Microsoft Fabric"
}

output "fabric_lakehouse_id" {
  value       = fabric_lakehouse.lakehouse.id
  description = "ID único del Lakehouse de Microsoft Fabric"
}
