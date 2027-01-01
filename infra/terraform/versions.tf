terraform {
  required_version = ">= 1.10"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }

  # The account's name comes from backend.hcl, which is not committed.
  backend "azurerm" {
    container_name   = "tfstate"
    key              = "dev.tfstate"
    use_azuread_auth = true
  }
}

provider "azurerm" {
  features {}
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  storage_use_azuread             = true # sign in as a person: the account has no usable keys
}
