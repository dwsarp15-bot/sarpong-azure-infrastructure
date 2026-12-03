
resource "azurerm_service_plan" "sarpong" {
  name                = "asp-sarpong-learning"
  resource_group_name = azurerm_resource_group.sarpong.name
  location            = azurerm_resource_group.sarpong.location
  os_type             = "Linux"
  sku_name            = "F1"
}

resource "azurerm_linux_web_app" "sarpong" {
  name                = "sarpong-sales-app-ghana-2026"
  resource_group_name = azurerm_resource_group.sarpong.name
  location            = azurerm_resource_group.sarpong.location
  service_plan_id     = azurerm_service_plan.sarpong.id
  identity {
    type = "SystemAssigned"
  }
  https_only                                     = true
  ftp_publish_basic_authentication_enabled       = false
  webdeploy_publish_basic_authentication_enabled = false

  site_config {
    always_on               = false
    minimum_tls_version     = "1.2"
    scm_minimum_tls_version = "1.2"
    ftps_state              = "Disabled"
    websockets_enabled      = true

    application_stack {
      python_version = "3.14"
    }

    app_command_line = "python -m streamlit run sarpong1.py --server.port 8000 --server.address 0.0.0.0"
  }
  logs {
    detailed_error_messages = false
    failed_request_tracing  = false

    application_logs {
      file_system_level = "Warning"
    }
  }
  app_settings = {
    SCM_DO_BUILD_DURING_DEPLOYMENT = "true"
  }
}
