# Firestore in modalità Native

Firestore è un database di documenti: i dati sono organizzati in collection, che contengono
documenti, e ogni documento può avere a sua volta subcollection. Una collection non si crea
esplicitamente: esiste dal momento in cui si scrive il primo documento al suo interno.

# Ricerca vettoriale

Firestore può memorizzare un campo di tipo vettore (l'embedding di un testo) ed eseguire la
ricerca dei vicini più prossimi con l'operazione find_nearest, senza un database vettoriale
separato. La dimensione massima di un vettore è 2048. Le misure di distanza supportate sono
EUCLIDEAN, COSINE e DOT_PRODUCT. Una singola query può restituire al massimo 1000 documenti.

# Indici vettoriali

Per usare find_nearest serve un indice vettoriale sul campo che contiene l'embedding. L'indice
si definisce per una singola collection e deve dichiarare la stessa dimensione dei vettori
scritti: se la dimensione non coincide, la query fallisce. La creazione dell'indice richiede
alcuni minuti. Se la query viene lanciata su una collection priva di indice, restituisce un
errore e non una lista vuota.

# Policy TTL

Una policy TTL elimina automaticamente i documenti il cui campo data (di tipo timestamp) è
nel passato. L'eliminazione non è immediata: avviene di solito entro 24 ore dalla scadenza. La
policy si definisce sul nome del campo e vale per tutte le collection con quel nome.
