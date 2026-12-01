# Unico punto in cui si decide come si chiamano le risorse. Le stesse regole sono replicate in
# sources/backend/src/sage/config.py e in .github/workflows/deploy.yml: tienile allineate.
locals {
  shared = var.resource_prefix != ""

  # Cloud Run e Artifact Registry: "sage" oppure "<prefisso>-sage".
  app_name = local.shared ? "${var.resource_prefix}-sage" : "sage"

  # Firestore: un database per persona, chiamato come il prefisso (in un progetto c'è un solo "(default)").
  firestore_database = local.shared ? var.resource_prefix : "(default)"

  # Bucket con i file di istruzioni dei personaggi.
  instructions_bucket = local.shared ? "${var.resource_prefix}-instructions" : "${var.project_id}-instructions"

  # Service account di runtime: account_id di 6-30 caratteri. Se "<prefisso>-sage-run" è
  # troppo lungo lo si accorcia e si aggiunge un hash del prefisso (deterministico).
  sa_full_id    = local.shared ? "${var.resource_prefix}-sage-run" : "sage-run"
  sa_account_id = length(local.sa_full_id) <= 30 ? local.sa_full_id : "${replace(substr(var.resource_prefix, 0, 17), "/-+$/", "")}-${substr(sha1(var.resource_prefix), 0, 6)}-run"

  # Le due basi di conoscenza (collection Firestore) e i personaggi.
  collections = ["chunks", "chunks_gcp"]
  personas    = ["dante", "telegrafico", "pirata"]
}
