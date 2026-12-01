# Cloud Run in sintesi

Cloud Run è il servizio serverless di Google Cloud che esegue container senza che si debbano
gestire server o cluster. Il container deve rispondere a richieste HTTP e ascoltare sulla porta
indicata dalla variabile d'ambiente PORT, che per impostazione predefinita vale 8080.

# Scalabilità e concorrenza

Con un numero minimo di istanze pari a zero, il servizio si spegne quando non riceve richieste e
si riaccende alla richiesta successiva: la prima risposta dopo lo spegnimento è più lenta e si
chiama cold start. Ogni istanza gestisce per impostazione predefinita fino a 80 richieste
contemporanee; il valore massimo configurabile della concorrenza è 1000. Il numero massimo di
istanze serve a limitare la scalabilità e quindi i costi.

# Timeout delle richieste

Il timeout predefinito di una richiesta è di 5 minuti. Per un servizio il valore massimo
configurabile è di 60 minuti. Se l'elaborazione dura più del timeout, la richiesta termina con
un errore.

# Revisioni

Ogni deploy crea una nuova revisione immutabile del servizio. Il traffico può essere diviso tra
più revisioni, per esempio il 90% sulla vecchia e il 10% sulla nuova (canary), e un rollback
consiste nel riportare il traffico su una revisione precedente.

# Identità e accesso

Il servizio gira con un service account, che determina i permessi del codice verso gli altri
servizi Google Cloud (Firestore, Vertex AI, Cloud Storage). L'accesso pubblico si concede
assegnando il ruolo roles/run.invoker a allUsers; senza questo ruolo le chiamate non
autenticate ricevono un errore 403.
