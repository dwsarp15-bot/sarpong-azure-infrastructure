
# Sarpong Virtual Network
resource "azurerm_virtual_network" "sarpong" {
  name                = "vnet-sarpong-learning"
  address_space       = ["10.10.0.0/16"]
  location            = azurerm_resource_group.sarpong.location
  resource_group_name = azurerm_resource_group.sarpong.name
}

# Sarpong Application Subnet
resource "azurerm_subnet" "sarpong" {
  name                 = "snet-sarpong-app"
  resource_group_name  = azurerm_resource_group.sarpong.name
  virtual_network_name = azurerm_virtual_network.sarpong.name
  address_prefixes     = ["10.10.1.0/24"]
}

# Sarpong Network Security Group
resource "azurerm_network_security_group" "sarpong" {
  name                = "nsg-sarpong-learning"
  location            = azurerm_resource_group.sarpong.location
  resource_group_name = azurerm_resource_group.sarpong.name

  # Azure default security rules apply.
  # Inbound internet traffic is denied by default.
  # Outbound traffic is allowed by default.
}

# Associate NSG with the application subnet
resource "azurerm_subnet_network_security_group_association" "sarpong" {
  subnet_id                 = azurerm_subnet.sarpong.id
  network_security_group_id = azurerm_network_security_group.sarpong.id
}
