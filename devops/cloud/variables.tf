variable "project_id" {
  description = "Progetto GCP (nel corso: il progetto condiviso its-ict-sage-csp26)."
  type        = string
}

variable "region" {
  description = "Regione delle risorse."
  type        = string
  default     = "europe-west6"
}

variable "resource_prefix" {
  description = "Progetto condiviso: il tuo prefisso (its-ict-sage-<nome>-<cognome>). Vuoto = progetto dedicato."
  type        = string
  default     = ""
}

variable "embedding_dimension" {
  description = "Dimensione dei vettori: deve coincidere con il modello di embedding (text-embedding-004 = 768)."
  type        = number
  default     = 768
}
