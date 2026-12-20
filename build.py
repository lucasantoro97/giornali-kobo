#!/usr/bin/env python3
"""Build the daily newspapers and the OPDS catalog for the Kobo Library app."""
import concurrent.futures
import datetime
import os
import shutil
import subprocess
import sys
import time
import zoneinfo

BASE_URL = "https://lucasantoro97.github.io/giornali-kobo"
KEEP_DAYS = 5
MAX_IMAGE_SIZE = "220x300"
ROME = zoneinfo.ZoneInfo("Europe/Rome")

ITALIAN = [
    ("libero", "Libero Quotidiano", "recipes/libero_quotidiano.recipe"),
    ("corriere", "Corriere della Sera", "recipes/corriere_della_sera_it.recipe"),
    ("repubblica", "la Repubblica", "recipes/la_republica.recipe"),
    ("lastampa", "La Stampa", "recipes/la_stampa.recipe"),
    ("sole24ore", "Il Sole 24 Ore", "recipes/ilsole24ore.recipe"),
    ("messaggero", "Il Messaggero", "recipes/il_messaggero.recipe"),
    ("ilfatto", "Il Fatto Quotidiano", "recipes/il_fatto.recipe"),
    ("ilpost", "Il Post", "recipes/il_post.recipe"),
    ("adnkronos", "Adnkronos", "recipes/adnkronos.recipe"),
    ("leggo", "Leggo", "recipes/leggo_it.recipe"),
]

INTERNATIONAL = [
    ("guardian", "The Guardian", "recipes/guardian.recipe"),
    ("bbc", "BBC News", "recipes/bbc.recipe"),
    ("independent", "The Independent", "recipes/independent.recipe"),
    ("daily_mail", "Daily Mail", "recipes/daily_mail.recipe"),
    ("nytimes", "The New York Times", "recipes/nytimes.recipe"),
    ("washpost", "The Washington Post", "recipes/washpost.recipe"),
    ("latimes", "Los Angeles Times", "recipes/latimes.recipe"),
    ("lemonde", "Le Monde", "recipes/lemonde.recipe"),
    ("liberation", "Libération", "recipes/liberation.recipe"),
    ("elpais", "El País", "recipes/elpais.recipe"),
    ("elmundo", "El Mundo", "recipes/elmundo.recipe"),
    ("elperiodico", "El Periódico", "recipes/elperiodico.recipe"),
    ("clarin", "Clarín", "recipes/clarin.recipe"),
    ("lanacion", "La Nación", "recipes/lanacion.recipe"),
    ("folha", "Folha de S.Paulo", "recipes/folha.recipe"),
    ("spiegel", "Der Spiegel", "recipes/spiegel.recipe"),
    ("spiegel_int", "Der Spiegel International", "recipes/spiegel_int.recipe"),
    ("zeit", "Die Zeit", "recipes/zeit.recipe"),
    ("faz", "Frankfurter Allgemeine Zeitung", "recipes/faz.recipe"),
    ("sueddeutsche", "Süddeutsche Zeitung", "recipes/sueddeutsche.recipe"),
    ("nzz", "Neue Zürcher Zeitung", "recipes/nzz.recipe"),
    ("japantimes", "The Japan Times", "recipes/japantimes.recipe"),
    ("timesofindia", "The Times of India", "recipes/timesofindia.recipe"),
    ("straitstimes", "The Straits Times", "recipes/straitstimes.recipe"),
    ("scmp", "South China Morning Post", "recipes/scmp.recipe"),
    ("aljazeera", "Al Jazeera", "recipes/aljazeera.recipe"),
    ("nzherald", "The New Zealand Herald", "recipes/nzherald.recipe"),
    ("smh", "The Sydney Morning Herald", "recipes/smh.recipe"),
    ("cbc", "CBC News", "recipes/cbc.recipe"),
    ("hurriyet", "Hürriyet", "recipes/hurriyet.recipe"),
    ("moscowtimes", "The Moscow Times", "recipes/moscowtimes.recipe"),
    ("kyivpost", "Kyiv Post", "recipes/kyivpost.recipe"),
]

ECONOMIA = [
    ("financial_times", "Financial Times", "recipes/financial_times.recipe"),
    ("bloomberg", "Bloomberg", "recipes/bloomberg.recipe"),
    ("bloomberg_businessweek", "Bloomberg Businessweek", "recipes/bloomberg-business-week.recipe"),
    ("barrons", "Barron's", "recipes/barrons.recipe"),
    ("handelsblatt", "Handelsblatt", "recipes/handelsblatt.recipe"),
    ("el_economista", "elEconomista.es", "recipes/el_economista.recipe"),
    ("business_standard", "Business Standard", "recipes/business_standard.recipe"),
    ("moneycontrol", "Moneycontrol", "recipes/moneycontrol.recipe"),
    ("hbr", "Harvard Business Review", "recipes/hbr.recipe"),
    ("fortune", "Fortune", "recipes/fortune_magazine.recipe"),
]

TECNOLOGIA = [
    ("mit_technology_review", "MIT Technology Review", "recipes/mit_technology_review.recipe"),
    ("wired", "Wired", "recipes/wired.recipe"),
    ("wired_daily", "Wired Daily", "recipes/wired_daily.recipe"),
    ("ars_technica", "Ars Technica", "recipes/ars_technica.recipe"),
    ("the_verge", "The Verge", "recipes/the_verge.recipe"),
    ("techcrunch", "TechCrunch", "recipes/techcrunch.recipe"),
    ("the_register", "The Register", "recipes/the_register.recipe"),
    ("hackernews", "Hacker News", "recipes/hackernews.recipe"),
    ("heise", "heise online", "recipes/heise.recipe"),
    ("punto_informatico", "Punto Informatico", "recipes/punto_informatico.recipe"),
    ("cnetnews", "CNET", "recipes/cnetnews.recipe"),
    ("zdnet_fr", "ZDNet.fr", "recipes/zdnet.fr.recipe"),
    ("engadget", "Engadget", "recipes/endgadget.recipe"),
    ("3dnews", "3DNews", "recipes/3dnews.recipe"),
    ("android_com_pl", "Android.com.pl", "recipes/android_com_pl.recipe"),
]

SECTIONS = [
    ("italiani", "Giornali italiani", ITALIAN),
    ("internazionali", "Giornali internazionali", INTERNATIONAL),
    ("economia", "Economia", ECONOMIA),
    ("tecnologia", "Tecnologia", TECNOLOGIA),
]

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def italian_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {MESI[d.month - 1]} {d.year}"


def esc(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def build_one(job):
    slug, title, recipe, today_iso, dst = job
    tmp = (dst[:-5] if dst.endswith(".epub") else dst) + ".new.epub"
    detail = ""
    for attempt in range(2):
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
            res = subprocess.run(
                ["ebook-convert", recipe, tmp, "--title", f"{title} {today_iso}",
                 "--epub-max-image-size", MAX_IMAGE_SIZE],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900,
            )
            ok = res.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 5000
            size = os.path.getsize(tmp) if os.path.exists(tmp) else 0
            tail = res.stdout.decode("utf-8", "replace").strip().splitlines()[-2:]
            detail = " / ".join(tail)[:220]
            if ok:
                os.replace(tmp, dst)
                return slug, True, size, detail
        except Exception as error:  # noqa: BLE001
            detail = str(error)
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
        if attempt == 0:
            time.sleep(5)
    return slug, False, 0, detail


def main():
    prev = sys.argv[1] if len(sys.argv) > 1 else ""
    out = sys.argv[2] if len(sys.argv) > 2 else "public"
    today = datetime.datetime.now(ROME).date()
    today_iso = today.isoformat()
    keep_from = (today - datetime.timedelta(days=KEEP_DAYS - 1)).isoformat()
    feed_root = os.path.join(out, "feed")
    os.makedirs(feed_root, exist_ok=True)

    # Bring over recent editions built by earlier runs.
    if prev and os.path.isdir(os.path.join(prev, "feed")):
        for _section, _section_title, papers in SECTIONS:
            for slug, _title, _recipe in papers:
                src_dir = os.path.join(prev, "feed", slug)
                if not os.path.isdir(src_dir):
                    continue
                dst_dir = os.path.join(feed_root, slug)
                os.makedirs(dst_dir, exist_ok=True)
                for name in os.listdir(src_dir):
                    if not name.endswith(".epub"):
                        continue
                    iso = name[:-5]
                    if iso >= keep_from and not os.path.exists(os.path.join(dst_dir, name)):
                        shutil.copy2(os.path.join(src_dir, name), os.path.join(dst_dir, name))

    # Fetch today's editions in parallel.
    jobs = []
    for _section, _section_title, papers in SECTIONS:
        for slug, title, recipe in papers:
            dst_dir = os.path.join(feed_root, slug)
            os.makedirs(dst_dir, exist_ok=True)
            jobs.append((slug, title, recipe, today_iso, os.path.join(dst_dir, today_iso + ".epub")))

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for slug, ok, size, detail in pool.map(build_one, jobs):
            print(f"[{slug}] {'OK' if ok else 'FAILED'} {size} bytes | {detail}", flush=True)

    updated = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    root_entries = []
    index_sections = []
    for section, section_title, papers in SECTIONS:
        section_entries = []
        section_rows = []
        for slug, title, _recipe in papers:
            folder = os.path.join(feed_root, slug)
            files = sorted((n[:-5] for n in os.listdir(folder) if n.endswith(".epub")), reverse=True)
            if not files:
                print(f"[{slug}] no editions, skipped from catalog")
                continue
            entries = []
            for iso in files:
                stamp = f"{iso}T05:00:00Z"
                link = f"{BASE_URL}/feed/{slug}/{iso}.epub"
                entries.append(f"""  <entry>
    <id>urn:giornali-kobo:{slug}:{iso}</id>
    <title>{esc(title)} — {italian_date(iso)}</title>
    <updated>{stamp}</updated>
    <author><name>{esc(title)}</name></author>
    <dc:language>it</dc:language>
    <link rel="http://opds-spec.org/acquisition" href="{link}" type="application/epub+zip"/>
  </entry>""")
            feed_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:opds="http://opds-spec.org/2010/catalog" xmlns:dc="http://purl.org/dc/terms/">
  <id>urn:giornali-kobo:{slug}</id>
  <title>{esc(title)}</title>
  <updated>{updated}</updated>
  <author><name>Giornali Kobo</name></author>
  <link rel="self" href="{BASE_URL}/feed/{slug}/index.xml" type="application/atom+xml;profile=opds-catalog"/>
  <link rel="start" href="{BASE_URL}/opds.xml" type="application/atom+xml;profile=opds-catalog"/>
{chr(10).join(entries)}
</feed>
"""
            with open(os.path.join(folder, "index.xml"), "w", encoding="utf-8") as fh:
                fh.write(feed_xml)
            section_entries.append(f"""  <entry>
    <id>urn:giornali-kobo:feed:{slug}</id>
    <title>{esc(title)}</title>
    <updated>{updated}</updated>
    <content type="text">Ultima edizione: {italian_date(files[0])}</content>
    <link rel="subsection" href="{BASE_URL}/feed/{slug}/index.xml" type="application/atom+xml;profile=opds-catalog"/>
  </entry>""")
            section_rows.append(f"<li><b>{esc(title)}</b> — ultima edizione: {italian_date(files[0])} (<a href=\"feed/{slug}/{files[0]}.epub\">EPUB</a>)</li>")
        if not section_entries:
            continue
        section_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:opds="http://opds-spec.org/2010/catalog">
  <id>urn:giornali-kobo:section:{section}</id>
  <title>{esc(section_title)}</title>
  <updated>{updated}</updated>
  <author><name>Giornali Kobo</name></author>
  <link rel="self" href="{BASE_URL}/feed/{section}/index.xml" type="application/atom+xml;profile=opds-catalog"/>
  <link rel="start" href="{BASE_URL}/opds.xml" type="application/atom+xml;profile=opds-catalog"/>
{chr(10).join(section_entries)}
</feed>
"""
        section_dir = os.path.join(feed_root, section)
        os.makedirs(section_dir, exist_ok=True)
        with open(os.path.join(section_dir, "index.xml"), "w", encoding="utf-8") as fh:
            fh.write(section_xml)
        count = len(section_entries)
        root_entries.append(f"""  <entry>
    <id>urn:giornali-kobo:section:{section}</id>
    <title>{esc(section_title)}</title>
    <updated>{updated}</updated>
    <content type="text">{count} testate, ultime edizioni</content>
    <link rel="subsection" href="{BASE_URL}/feed/{section}/index.xml" type="application/atom+xml;profile=opds-catalog"/>
  </entry>""")
        index_sections.append(f"<h2>{esc(section_title)}</h2><ul>" + "".join(section_rows) + "</ul>")

    root_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:opds="http://opds-spec.org/2010/catalog">
  <id>urn:giornali-kobo:root</id>
  <title>Giornali del giorno</title>
  <updated>{updated}</updated>
  <author><name>Giornali Kobo</name></author>
  <link rel="self" href="{BASE_URL}/opds.xml" type="application/atom+xml;profile=opds-catalog"/>
  <link rel="start" href="{BASE_URL}/opds.xml" type="application/atom+xml;profile=opds-catalog"/>
{chr(10).join(root_entries)}
</feed>
"""
    with open(os.path.join(out, "opds.xml"), "w", encoding="utf-8") as fh:
        fh.write(root_xml)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write("<!doctype html><html lang=\"it\"><meta charset=\"utf-8\"><title>Giornali Kobo</title>"
                 "<h1>Giornali Kobo</h1>" + "".join(index_sections) + "</html>")
    print("Catalog written:", os.path.join(out, "opds.xml"))


if __name__ == "__main__":
    main()
