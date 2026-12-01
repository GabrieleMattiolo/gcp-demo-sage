# Firestore in modalità Native, un database per persona (nome = prefisso).
resource "google_firestore_database" "sage" {
  project     = var.project_id
  name        = local.firestore_database
  location_id = var.region
  type        = "FIRESTORE_NATIVE"

  depends_on = [google_project_service.apis]
}

# Indice vettoriale sul campo `embedding`, uno per ogni collection:
#   - chunks      -> base di conoscenza "sage"
#   - chunks_gcp  -> base di conoscenza "gcp"
# La dimensione deve essere uguale a quella dei vettori scritti (768), altrimenti la query
# fallisce. Una collection senza indice dà errore, non una lista vuota.
resource "google_firestore_index" "chunks" {
  project     = var.project_id
  database    = google_firestore_database.sage.name
  collection  = "chunks"
  query_scope = "COLLECTION"

  fields {
    field_path = "embedding"
    vector_config {
      dimension = var.embedding_dimension
      flat {}
    }
  }
}

resource "google_firestore_index" "chunks_gcp" {
  project     = var.project_id
  database    = google_firestore_database.sage.name
  collection  = "chunks_gcp"
  query_scope = "COLLECTION"

  fields {
    field_path = "embedding"
    vector_config {
      dimension = var.embedding_dimension
      flat {}
    }
  }

  # Firestore crea gli indici uno alla volta: in sequenza evitiamo errori di concorrenza.
  depends_on = [google_firestore_index.chunks]
}
