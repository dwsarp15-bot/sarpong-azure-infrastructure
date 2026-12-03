
output "resource_group_name" {
  description = "Name of the Sarpong Resource Group"
  value       = azurerm_resource_group.sarpong.name
}

output "resource_group_location" {
  description = "Azure region of the Sarpong Resource Group"
  value       = azurerm_resource_group.sarpong.location
}

output "resource_group_id" {
  description = "Unique ID of the Sarpong Resource Group"
  value       = azurerm_resource_group.sarpong.id
}
