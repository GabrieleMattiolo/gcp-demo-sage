# Vertex AI in sintesi

Vertex AI è la piattaforma di Google Cloud per i modelli di intelligenza artificiale. Nel corso
si usano due famiglie di modelli: un modello Gemini per generare il testo delle risposte e un
modello di embedding per trasformare un testo in un vettore.

# Embedding

Il modello di embedding usato nel corso, text-embedding-004, produce vettori di 768 dimensioni.
Lo stesso modello deve essere usato sia per indicizzare i documenti sia per calcolare
l'embedding della domanda, altrimenti la ricerca per similarità non ha significato. La
dimensione dell'indice vettoriale deve essere uguale a quella del modello.

# Quote ed errori

Le richieste a Vertex AI sono soggette a quote per progetto e per regione. Quando la quota è
esaurita il servizio risponde con l'errore 429 (resource exhausted). La strategia consigliata è
riprovare dopo una pausa crescente, il cosiddetto exponential backoff, invece di ripetere subito
la stessa richiesta.

# Permessi

Un service account può chiamare i modelli di Vertex AI se ha il ruolo roles/aiplatform.user.
Il ruolo si assegna al service account con cui gira il servizio, non all'utente che sviluppa.
