"""Régénère sitemap.xml avec l'accueil et chaque fiche article (lecture publique Firestore)."""
import json, urllib.parse, urllib.request
from xml.sax.saxutils import escape

SITE = "https://carlashoes.tn/"
API = "https://firestore.googleapis.com/v1/projects/carla-shoes-81316/databases/(default)/documents/products?pageSize=300"

def fetch():
    docs, token = [], ""
    while True:
        url = API + (f"&pageToken={urllib.parse.quote(token)}" if token else "")
        with urllib.request.urlopen(url, timeout=30) as r:
            d = json.load(r)
        docs += d.get("documents", [])
        token = d.get("nextPageToken")
        if not token:
            return docs

docs = sorted(fetch(), key=lambda d: d["name"])
newest = max((d["updateTime"][:10] for d in docs), default=None)
rows = [(SITE, newest, "daily", "1.0")]
for d in docs:
    pid = d["name"].rsplit("/", 1)[-1]
    rows.append((SITE + "?produit=" + urllib.parse.quote(pid), d["updateTime"][:10], "weekly", "0.8"))

out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, mod, freq, prio in rows:
    out.append("  <url>")
    out.append(f"    <loc>{escape(loc)}</loc>")
    if mod:
        out.append(f"    <lastmod>{mod}</lastmod>")
    out.append(f"    <changefreq>{freq}</changefreq>")
    out.append(f"    <priority>{prio}</priority>")
    out.append("  </url>")
out.append("</urlset>")
with open("sitemap.xml", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out) + "\n")
print(f"sitemap.xml : {len(rows)} adresses")
