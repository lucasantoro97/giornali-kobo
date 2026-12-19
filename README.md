# Giornali Kobo

Edicola OPDS quotidiana per il Kobo (app Cobalt Library).

- `opds.xml` — catalogo radice (Giornali italiani / Giornali internazionali)
- `feed/<sezione>/index.xml` — elenco testate della sezione
- `feed/<giornale>/index.xml` — edizioni disponibili (ultimi 5 giorni)
- `feed/<giornale>/<AAAA-MM-GG>.epub` — edizione del giorno

Aggiornata ogni mattina alle 05:00 (ora italiana) da GitHub Actions con le ricette Calibre.
Include 10 quotidiani italiani e 33 internazionali.
