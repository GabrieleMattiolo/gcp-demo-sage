# Provider e backend dello state.
#
# Il backend è "parziale": bucket e prefix non sono scritti qui ma passati da terraform init
# con -backend-config (lo fa la pipeline terraform.yml; in locale si usa backend.hcl).
terraform {
  required_version = ">= 1.6"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }

  backend "gcs" {}
}

provider "google" {
  project = var.project_id
  region  = var.region
}
