# Giornali Kobo

Edicola OPDS quotidiana per il Kobo (app Cobalt Library).

- `opds.xml` — catalogo radice (una voce per giornale)
- `feed/<giornale>/index.xml` — edizioni disponibili (ultimi 7 giorni)
- `feed/<giornale>/<AAAA-MM-GG>.epub` — edizione del giorno

Aggiornata ogni mattina alle 05:00 (ora italiana) da GitHub Actions con le ricette Calibre.
