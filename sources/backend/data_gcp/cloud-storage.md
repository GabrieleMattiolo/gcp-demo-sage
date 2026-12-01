# Cloud Storage in sintesi

Cloud Storage è il servizio di archiviazione di oggetti di Google Cloud. Gli oggetti (file) si
trovano in bucket. Il nome di un bucket è unico a livello globale, tra tutti i progetti di tutti
i clienti, e può contenere da 3 a 63 caratteri tra lettere minuscole, numeri, trattini e
trattini bassi.

# Classi di archiviazione

Le classi differiscono per costo di archiviazione e per durata minima di conservazione.
Standard non ha durata minima ed è adatta ai dati usati spesso. Nearline ha una durata minima
di 30 giorni, Coldline di 90 giorni e Archive di 365 giorni: eliminare un oggetto prima della
scadenza non fa risparmiare, perché si paga comunque la durata minima.

# Oggetti

Un oggetto non si modifica in parte: per cambiarlo si carica una nuova versione dello stesso
nome, che sostituisce la precedente. Con il versioning attivo le versioni precedenti restano
disponibili. Le regole di lifecycle permettono di cancellare o spostare di classe gli oggetti in
base all'età.

# Accesso

Con uniform bucket-level access i permessi si gestiscono solo con IAM e non per singolo oggetto.
Con la public access prevention impostata su enforced il bucket non può essere reso pubblico.
Il ruolo roles/storage.objectViewer consente di leggere gli oggetti ma non di scriverli né di
cancellarli.
