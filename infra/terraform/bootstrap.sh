#!/usr/bin/env bash
# One-time setup of what Terraform cannot create for itself: the resource group and the storage account with its
# own state in it. Terraform takes both over afterwards (the import blocks in main.tf).
#
#   infra/terraform/bootstrap.sh            dry run: prints the commands and changes nothing
#   infra/terraform/bootstrap.sh --apply    runs them
#
# Needs `az login` and a filled-in terraform.tfvars. Nothing here is a secret.
set -euo pipefail
cd "$(dirname "$0")"

apply=0
[ "${1:-}" = "--apply" ] && apply=1

value() { sed -nE "s/^$1[[:space:]]*=[[:space:]]*\"([^\"]+)\".*/\1/p" terraform.tfvars; }
account="$(value storage_account_name)"
id="$(value subscription_id)"
group="rg-whcoach-dev-mxc-001"
location="mexicocentral"
tags=(app=whcoach env=dev)
[ -n "$account" ] && [ -n "$id" ] || { echo "Fill in terraform.tfvars first (see terraform.tfvars.example)."; exit 1; }

# Always the subscription of the settings, whatever `az account set` says now. By id: two of them share one name.
name="$(az account show --subscription "$id" --query name -o tsv)"
me="$(az ad signed-in-user show --query id -o tsv)"

run() {
  echo "+ $*"
  if [ "$apply" = 1 ]; then "$@" --only-show-errors -o none; fi
}

echo "Subscription: $name   Region: $location   Resource group: $group"
[ "$apply" = 1 ] || echo "(dry run: nothing is changed; add --apply to run)"

run az group create --subscription "$id" --name "$group" --location "$location" --tags "${tags[@]}"
run az storage account create --subscription "$id" --name "$account" --resource-group "$group" --location "$location" \
  --sku Standard_LRS --kind StorageV2 --min-tls-version TLS1_2 --https-only true --allow-blob-public-access false \
  --allow-shared-key-access false --tags "${tags[@]}"
scope="/subscriptions/$id/resourceGroups/$group/providers/Microsoft.Storage/storageAccounts/$account"
run az role assignment create --subscription "$id" --assignee-object-id "$me" --assignee-principal-type User \
  --role "Storage Blob Data Contributor" --scope "$scope"
if [ "$apply" = 1 ]; then echo "Waiting for the role to take effect..."; sleep 60; fi
run az storage container create --subscription "$id" --name tfstate --account-name "$account" --auth-mode login
