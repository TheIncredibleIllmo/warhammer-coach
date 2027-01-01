# Terraform: the library in Azure

One private storage account in a resource group of its own, in the same subscription as Colorly. What is in it: [docs/library.md](../../docs/library.md).

| Resource | Name | Pattern |
| :--- | :--- | :--- |
| Resource group | `rg-whcoach-dev-mxc-001` | Cloud Adoption Framework: type, workload, environment, region, number |
| Storage account | in `terraform.tfvars`, not in the repo | `st` + workload + purpose + environment + number, only a-z and 0-9, at most 24 |
| Containers | `library`, `tfstate` | |

The names follow Colorly's. `mxc` is Mexico Central. Terraform checks the pattern of the account's name.

## Run it
1. Copy the two `.example` files and fill them in. Git ignores the copies. Use the subscription's **id**: two of them share a name.
2. Once: `./bootstrap.sh` shows what it would do, `./bootstrap.sh --apply` makes the group and the account, because Terraform keeps its state in there.
3. `terraform init -backend-config=backend.hcl`, then `terraform plan`. Read it before `terraform apply`.

`prevent_destroy` guards the group, the account and the `library` container: the account is the only copy of the files and holds the state.
