variable "environment" {
  type        = string
  description = "Entorno de despliegue (ej. dev, prod)"
  default     = "dev"
}

variable "location" {
  type        = string
  description = "Región de Azure para los recursos de soporte (ej. Key Vault, Storage Account)"
  default     = "eastus2"
}

variable "prefix" {
  type        = string
  description = "Prefijo para la nomenclatura unificada de recursos de LogiTrack"
  default     = "logitrack"
}

variable "fabric_workspace_display_name" {
  type        = string
  description = "Nombre visible del Workspace en Microsoft Fabric"
  default     = "LogiTrack_Workspace_Dev"
}

variable "fabric_capacity_id" {
  type        = string
  description = "ID de la capacidad de Fabric asignada"
  default     = ""
}