# Terraform su Google Cloud

Terraform descrive l'infrastruttura in file dichiarativi. Il comando plan mostra le modifiche
che verrebbero fatte, il comando apply le esegue. Lo stato (state) tiene traccia delle risorse
gestite e, in un lavoro di gruppo, si conserva in un bucket di Cloud Storage come backend
remoto, così che tutti vedano lo stesso stato.

# Deriva dallo stato

Una risorsa creata a mano dalla console o con gcloud non è nello state: Terraform non la
conosce e un'infrastruttura così non è riproducibile. Se invece una risorsa gestita da Terraform
viene modificata a mano, nel plan successivo compare una differenza che Terraform tenta di
annullare. Il blocco lifecycle con ignore_changes serve a ignorare di proposito alcuni attributi,
per esempio l'immagine di Cloud Run, pubblicata dalla pipeline applicativa.

# Pipeline con GitHub Actions

Le pipeline di GitHub Actions si autenticano su Google Cloud con Workload Identity Federation,
senza chiavi di service account salvate nel repository: GitHub presenta un token temporaneo e
Google lo scambia con le credenziali del service account della pipeline.
