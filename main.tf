terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

provider "azurerm" {
  features {}
  use_cli = true
}
resource "azurerm_resource_group" "sarpong" {
  name     = var.resource_group_name
  location = var.location
}