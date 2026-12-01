# Repository Docker dove la pipeline deploy.yml pubblica l'immagine dell'API.
resource "google_artifact_registry_repository" "sage" {
  project       = var.project_id
  location      = var.region
  repository_id = local.app_name
  format        = "DOCKER"

  depends_on = [google_project_service.apis]
}
