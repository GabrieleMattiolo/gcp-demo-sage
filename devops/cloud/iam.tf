# Service account con cui gira Cloud Run: determina cosa può fare il codice verso gli altri
# servizi Google Cloud. Solo i permessi che servono (privilegio minimo).
resource "google_service_account" "sage_run" {
  project      = var.project_id
  account_id   = local.sa_account_id
  display_name = "Sage - runtime Cloud Run"

  depends_on = [google_project_service.apis]
}

# Chiamare i modelli Vertex AI (Gemini ed embedding).
resource "google_project_iam_member" "run_vertex" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.sage_run.email}"
}

# Leggere e scrivere i documenti Firestore (chunks, chunks_gcp, conversations).
# NB: il ruolo è a livello di progetto; si potrebbe restringere al solo database con una IAM Condition.
resource "google_project_iam_member" "run_firestore" {
  project = var.project_id
  role    = "roles/datastore.user"
  member  = "serviceAccount:${google_service_account.sage_run.email}"
}

# Leggere (solo leggere) i file di istruzioni: il ruolo è assegnato sul singolo bucket, non sul progetto.
resource "google_storage_bucket_iam_member" "run_instructions_reader" {
  bucket = google_storage_bucket.instructions.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.sage_run.email}"
}
