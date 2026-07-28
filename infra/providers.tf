terraform {
  required_version = ">= 1.5.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
    fabric = {
      source = "microsoft/fabric"
      # Permite usar la version mas reciente publicada
    }
  }
}

provider "azurerm" {
  features {}
}

provider "fabric" {
  # La autenticación se gestionará vía Azure CLI o Service Principal
}
