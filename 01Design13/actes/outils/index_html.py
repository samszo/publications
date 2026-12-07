#!/usr/bin/env python3
"""Construit l'index de fin d'ouvrage de la version html.

Lancé automatiquement par Quarto après le rendu (project: post-render dans
_quarto.yml). Le filtre style/index.lua a entouré chaque terme d'un
<span id="idx-N" class="idx" data-entree="Entrée!Sous-entrée">. Ce script
relève ces repères dans toutes les pages html du livre et remplit la page
index-termes.html avec des liens vers chaque occurrence.
"""
import glob, html, os, re, sys, unicodedata

SORTIE = os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book")
PAGE = os.path.join(SORTIE, "index-termes.html")
SPAN = re.compile(r'<span id="(idx-\d+)" class="idx" data-entree="([^"]+)"')
TITRE = re.compile(r'<h1 class="title">(.*?)</h1>', re.S)
AUTEURS = re.compile(r'<div class="auteurs">\s*<p>(.*?)</p>', re.S)


def cle(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def main():
    if not os.path.exists(PAGE):
        return  # rendu sans html (pdf/docx seuls)
    pages = sorted(glob.glob(os.path.join(SORTIE, "chapitres", "*.html")))
    entrees = {}  # "Entrée" -> {"Sous-entrée" ou "" -> [(page, titre, [ids])]}
    for p in pages:
        texte = open(p, encoding="utf-8").read()
        m, a = TITRE.search(texte), AUTEURS.search(texte)
        titre = html.unescape(re.sub(r"<[^>]+>", "", m.group(1)).strip()) if m else os.path.basename(p)
        # libellé court : les noms des auteurs, sans les renvois aux affiliations
        nom = html.unescape(re.sub(r"<[^>]+>|\s*\([\d,\s]+\)", "", a.group(1)).strip()) if a else titre
        titre = (nom, titre)
        url = os.path.relpath(p, SORTIE).replace(os.sep, "/")
        occ = {}
        for ident, entree in SPAN.findall(texte):
            occ.setdefault(html.unescape(entree), []).append(ident)
        for entree, ids in occ.items():
            tete, _, sous = entree.partition("!")
            entrees.setdefault(tete, {}).setdefault(sous, []).append((url, titre, ids))

    def liens(refs):
        out = []
        for url, (nom, titre), ids in refs:
            n = " ".join(f'<a href="{url}#{i}">{k}</a>' for k, i in enumerate(ids, 1))
            out.append(f'<div class="ref"><a href="{url}#{ids[0]}" title="{html.escape(titre)}">'
                       f'{html.escape(nom)}</a> : {n}</div>')
        return "".join(out)

    corps, lettre = [], None
    for tete in sorted(entrees, key=cle):
        l = cle(tete)[0].upper()
        if l != lettre:
            if lettre:
                corps.append("</dl>")
            corps.append(f'<h2 class="lettre anchored" id="lettre-{l}">{l}</h2><dl>')
            lettre = l
        corps.append(f"<dt>{html.escape(tete)}</dt>")
        sous = entrees[tete]
        if "" in sous:
            corps.append(f"<dd>{liens(sous[''])}</dd>")
        for s in sorted((k for k in sous if k), key=cle):
            corps.append(f'<dd><span class="sous">{html.escape(s)}</span>{liens(sous[s])}</dd>')
    if lettre:
        corps.append("</dl>")
    page = open(PAGE, encoding="utf-8").read()
    page, n = re.subn(r'(<div id="index-ouvrage"[^>]*>).*?(</div>)',
                      lambda m: m.group(1) + "\n".join(corps) + m.group(2), page, count=1, flags=re.S)
    if n:
        open(PAGE, "w", encoding="utf-8").write(page)
        print(f"Index html : {len(entrees)} entrées, {len(pages)} chapitres.")
    else:
        print("Index html : bloc #index-ouvrage introuvable dans index-termes.html", file=sys.stderr)


if __name__ == "__main__":
    main()
