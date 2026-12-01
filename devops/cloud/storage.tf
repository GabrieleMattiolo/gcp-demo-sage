# Bucket con i file di istruzioni dei personaggi (task 2): <prefisso>-instructions.
resource "google_storage_bucket" "instructions" {
  name     = local.instructions_bucket
  project  = var.project_id
  location = var.region

  # Permessi solo via IAM (non per singolo oggetto) e mai pubblico.
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  # I file sono rigenerabili da questo repository: si può eliminare il bucket anche se non è vuoto.
  force_destroy = true

  depends_on = [google_project_service.apis]
}

# I tre file, caricati senza modifiche da devops/cloud/instructions/. Il nome dell'oggetto
# deve essere esattamente <persona>.md, perché è il nome che il codice va a leggere.
resource "google_storage_bucket_object" "persona" {
  for_each = toset(local.personas)

  name         = "${each.key}.md"
  bucket       = google_storage_bucket.instructions.name
  source       = "${path.module}/instructions/${each.key}.md"
  content_type = "text/markdown"
}
