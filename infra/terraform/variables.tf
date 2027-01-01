variable "subscription_id" {
  type        = string
  description = "The subscription, by id: two of the owner's share one name. Kept out of the repo."
}

variable "storage_account_name" {
  type        = string
  description = "st + workload + purpose + environment + number. Kept out of the repo."

  validation {
    condition     = can(regex("^stwhcoach[a-z]+dev[0-9]{3}$", var.storage_account_name)) && length(var.storage_account_name) <= 24
    error_message = "Use stwhcoach<purpose>dev<three digits>, lower case, at most 24 characters."
  }
}
