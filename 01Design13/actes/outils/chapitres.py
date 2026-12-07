#!/usr/bin/env python3
"""Génère chaque chapitre du livre isolément, en docx, pdf et html.

Le projet est de type « book » : `quarto render chapitre.qmd` y reconstruirait
tout le livre et viderait _book/. Ce script copie donc les chapitres dans un
dossier temporaire hors du projet, avec un _quarto.yml qui reprend les réglages
du livre (reference.docx, bibliographie, CSL, filtres, gabarit 01d.tex…), puis
rend chaque chapitre un par un. Les fichiers produits vont dans _chapitres/.
_book/ n'est jamais touché.

Usage (depuis le dossier du projet Quarto) :
    python3 outils/chapitres.py                       # tous les chapitres, 3 formats
    python3 outils/chapitres.py 04-choquet 12         # seulement ces chapitres
    python3 outils/chapitres.py --to pdf              # un seul format
    python3 outils/chapitres.py --to docx,html 07

Un chapitre se désigne par son nom de fichier (sans .qmd) ou par son numéro.
"""
import argparse, glob, os, re, shutil, subprocess, sys, tempfile, time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPITRES = os.path.join(RACINE, "chapitres")
SORTIE = os.path.join(RACINE, "_chapitres")
FORMATS = ["docx", "pdf", "html"]
EXT = {"docx": ".docx", "pdf": ".pdf", "html": ".html"}


def config_chapitre():
    """_quarto.yml du livre, sans les clés project/book ni la table des matières."""
    lignes = open(os.path.join(RACINE, "_quarto.yml"), encoding="utf-8").read().splitlines()
    garde, ignore = [], False
    for l in lignes:
        if l and not l[0].isspace() and not l.startswith("#"):
            ignore = l.split(":")[0] in ("project", "book")
        if ignore or re.match(r"\s*toc(-depth|-title)?\s*:", l):
            continue
        garde.append(l)
    texte = "\n".join(garde)
    # Version html autonome (images et scripts intégrés dans le fichier).
    if re.search(r"^  html:", texte, re.M):
        texte = re.sub(r"^  html:\n", "  html:\n    embed-resources: true\n", texte, count=1, flags=re.M)
    else:
        texte = texte.replace("format:\n", "format:\n  html:\n    embed-resources: true\n    lang: fr\n", 1)
    return "project:\n  type: default\n\ntoc: false\n" + texte + "\n"


def preparer(tmp):
    for nom in ("style", "references.bib", "index_termes.yml"):
        src = os.path.join(RACINE, nom)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(tmp, nom))
        elif os.path.exists(src):
            shutil.copy2(src, tmp)
    images = os.path.join(CHAPITRES, "images")
    if os.path.isdir(images):
        shutil.copytree(images, os.path.join(tmp, "images"))
    with open(os.path.join(tmp, "_quarto.yml"), "w", encoding="utf-8") as f:
        f.write(config_chapitre())


def choisir(demandes):
    tous = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(CHAPITRES, "*.qmd")))
    if not demandes:
        return tous
    choix = []
    for d in demandes:
        d = os.path.basename(d).removesuffix(".qmd")
        trouves = [c for c in tous if c == d or c.split("-")[0] == d.zfill(2)]
        if not trouves:
            sys.exit(f"Chapitre introuvable : {d} (disponibles : {', '.join(tous)})")
        choix += [c for c in trouves if c not in choix]
    return choix


def chromium():
    """Dans le conteneur cloud, Quarto a besoin qu'on lui indique Chromium (Mermaid)."""
    if os.environ.get("QUARTO_CHROMIUM"):
        return
    for p in sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")):
        os.environ["QUARTO_CHROMIUM"] = p
        return


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chapitres", nargs="*", help="noms ou numéros de chapitres (défaut : tous)")
    ap.add_argument("--to", default=",".join(FORMATS), help="formats séparés par des virgules (défaut : docx,pdf,html)")
    ap.add_argument("--garder", action="store_true", help="conserver le dossier temporaire (débogage)")
    a = ap.parse_args()
    formats = [f.strip() for f in a.to.split(",") if f.strip()]
    for f in formats:
        if f not in FORMATS:
            sys.exit(f"Format inconnu : {f} (possibles : {', '.join(FORMATS)})")
    quarto = shutil.which("quarto")
    if not quarto:
        sys.exit("Quarto est introuvable dans le PATH.")
    chromium()
    os.makedirs(SORTIE, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="01d13-chapitres-")
    preparer(tmp)
    echecs, debut = [], time.time()
    try:
        for chap in choisir(a.chapitres):
            shutil.copy2(os.path.join(CHAPITRES, chap + ".qmd"), tmp)
            for fmt in formats:
                print(f"→ {chap}.{fmt} …", flush=True)
                r = subprocess.run([quarto, "render", chap + ".qmd", "--to", fmt],
                                   cwd=tmp, capture_output=True, text=True)
                produit = os.path.join(tmp, chap + EXT[fmt])
                if r.returncode == 0 and os.path.exists(produit):
                    shutil.move(produit, os.path.join(SORTIE, chap + EXT[fmt]))
                    print(f"  ✓ _chapitres/{chap}{EXT[fmt]}")
                else:
                    echecs.append(f"{chap}.{fmt}")
                    sortie = (r.stdout + r.stderr).splitlines()
                    # La cause réelle (paquet ou police introuvable) est souvent bien avant la fin.
                    causes = [l for l in sortie if re.search(r"Error|not found|cannot be found|finding package|^!", l)]
                    print("  ✗ échec\n" + "\n".join(dict.fromkeys(causes[:10] + sortie[-8:])))
                    # Copie du .log et du .tex dans _chapitres/erreurs/ (le dossier temporaire est caché sur Mac)
                    erreurs = os.path.join(SORTIE, "erreurs")
                    for ext in (".log", ".tex"):
                        f = os.path.join(tmp, chap + ext)
                        if os.path.exists(f):
                            os.makedirs(erreurs, exist_ok=True)
                            shutil.copy2(f, erreurs)
                    log = os.path.join(tmp, chap + ".log")
                    if os.path.exists(log):
                        lignes = open(log, encoding="utf-8", errors="replace").read().splitlines()
                        for i, l in enumerate(lignes):
                            if l.startswith("!"):
                                print("  LaTeX : " + "\n          ".join(lignes[i:i + 4]))
                                break
                        print(f"  Journal et .tex copiés dans _chapitres/erreurs/ (chercher « ! » dans {chap}.log)")
    finally:
        if a.garder:
            print(f"Dossier temporaire conservé : {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    print(f"\nTerminé en {time.time() - debut:.0f} s. Fichiers dans {SORTIE}")
    if echecs:
        print("Échecs : " + ", ".join(echecs))
        sys.exit(1)


if __name__ == "__main__":
    main()
