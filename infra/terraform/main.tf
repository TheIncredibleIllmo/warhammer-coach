# The library: one private storage account that holds the owner's texts, photos and maps, and Terraform's own state.
# Names follow the Cloud Adoption Framework, as in Colorly: type-workload-environment-region-number.

data "azurerm_client_config" "current" {}

locals {
  workload    = "whcoach"
  environment = "dev"
  region_code = "mxc" # mexicocentral
  instance    = "001"
  tags        = { app = local.workload, env = local.environment }
  rg_name     = "rg-${local.workload}-${local.environment}-${local.region_code}-${local.instance}"
  rg_id       = "/subscriptions/${data.azurerm_client_config.current.subscription_id}/resourceGroups/${local.rg_name}"
}

# bootstrap.sh makes these two, because the state needs a place before Terraform can run.
import {
  to = azurerm_resource_group.main
  id = local.rg_id
}

import {
  to = azurerm_storage_account.library
  id = "${local.rg_id}/providers/Microsoft.Storage/storageAccounts/${var.storage_account_name}"
}

resource "azurerm_resource_group" "main" {
  name     = local.rg_name
  location = "mexicocentral"
  tags     = local.tags

  lifecycle {
    prevent_destroy = true
  }
}

resource "azurerm_storage_account" "library" {
  name                            = var.storage_account_name
  resource_group_name             = azurerm_resource_group.main.name
  location                        = azurerm_resource_group.main.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  access_tier                     = "Hot"
  min_tls_version                 = "TLS1_2"
  https_traffic_only_enabled      = true
  allow_nested_items_to_be_public = false
  shared_access_key_enabled       = false
  default_to_oauth_authentication = true
  tags                            = local.tags

  blob_properties {
    versioning_enabled = true

    delete_retention_policy {
      days = 30
    }

    container_delete_retention_policy {
      days = 30
    }
  }

  lifecycle {
    prevent_destroy = true # it is the only copy, and it holds this state
  }
}

resource "azurerm_storage_container" "library" {
  name                  = "library"
  storage_account_id    = azurerm_storage_account.library.id
  container_access_type = "private"

  lifecycle {
    prevent_destroy = true
  }
}
