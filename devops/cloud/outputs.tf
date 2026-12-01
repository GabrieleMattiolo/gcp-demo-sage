output "cloud_run_url" {
  description = "URL del servizio: aggiungi /docs per provarlo, POST /api/ask per usarlo."
  value       = google_cloud_run_v2_service.sage.uri
}

output "instructions_bucket" {
  value = google_storage_bucket.instructions.name
}

output "firestore_database" {
  value = google_firestore_database.sage.name
}
