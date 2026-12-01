# IAM in sintesi

IAM (Identity and Access Management) stabilisce chi può fare cosa su quali risorse. Un binding
associa un principal (un utente, un gruppo o un service account) a un ruolo su una risorsa. Il
ruolo è un insieme di permessi.

# Principio del privilegio minimo

Ogni identità deve avere solo i permessi che le servono. I ruoli di base Owner, Editor e Viewer
sono molto ampi e sono sconsigliati per i carichi di lavoro: conviene usare ruoli predefiniti più
specifici, per esempio roles/storage.objectViewer per leggere i file di un bucket. Quando
possibile, il ruolo si assegna sulla risorsa (per esempio il singolo bucket) e non sull'intero
progetto.

# Service account

Un service account è l'identità di un'applicazione, non di una persona. Il servizio Cloud Run
gira con il service account indicato nella sua configurazione. In locale, invece, le Application
Default Credentials usano l'utente che ha eseguito il login: per questo un programma può
funzionare sul proprio computer e fallire con un errore 403 una volta pubblicato, se al service
account manca un ruolo.

# Propagazione

Le modifiche ai permessi non sono sempre immediate: possono servire alcuni minuti prima che un
nuovo ruolo sia effettivo.
