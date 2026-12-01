# Il servizio che espone /api/ask.
#
# L'immagine qui è solo un segnaposto pubblico: quella vera la pubblica la pipeline applicativa
# (.github/workflows/deploy.yml, `gcloud run deploy --image ...`). Per questo Terraform la
# ignora (lifecycle.ignore_changes) e non la riporta al segnaposto a ogni apply.
resource "google_cloud_run_v2_service" "sage" {
  project             = var.project_id
  name                = local.app_name
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    service_account = google_service_account.sage_run.email

    scaling {
      min_instance_count = 0
      max_instance_count = 2
    }

    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello"

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
      }

      env {
        name  = "SAGE_PROJECT_ID"
        value = var.project_id
      }
      env {
        name  = "SAGE_REGION"
        value = var.region
      }
      env {
        name  = "SAGE_RESOURCE_PREFIX"
        value = var.resource_prefix
      }
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].containers[0].image,
      client,
      client_version,
    ]
  }

  depends_on = [
    google_project_service.apis,
    google_project_iam_member.run_vertex,
    google_project_iam_member.run_firestore,
    google_storage_bucket_iam_member.run_instructions_reader,
    google_firestore_database.sage,
  ]
}

# Accesso pubblico: senza roles/run.invoker per allUsers le chiamate non autenticate
# ricevono 403 (serve al test automatico che chiamerà il servizio).
resource "google_cloud_run_v2_service_iam_member" "public" {
  project  = var.project_id
  location = google_cloud_run_v2_service.sage.location
  name     = google_cloud_run_v2_service.sage.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
