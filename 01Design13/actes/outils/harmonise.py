"""Étape 2 : harmonisation de la mise en forme des chapitres (idempotent sur la sortie de build_chapters.py).
Toute intervention est consignée dans journal_harmonisation.md."""
import re, os, sys, shutil
OUT = sys.argv[1]; CH = f"{OUT}/chapitres"; ARCH = f"{OUT}/archives/propositions"
GH = sys.argv[2] if len(sys.argv) > 2 else None   # source qmd GitHub de Szoniecky
os.makedirs(ARCH, exist_ok=True)
journal = {}
def log(k, msg): journal.setdefault(k, []).append(msg)

A_COMPLETER = "[À compléter par les auteurs]{.a-completer}"
TO_PROVIDE = "[To be provided by the authors]{.a-completer}"

def bloc_resume(paras, motscles=None):
    r = "::: {.resume}\n**Résumé.** " + "\n\n".join(paras) + "\n:::\n\n"
    r += "::: {.motscles}\n**Mots-clés.** " + (motscles or A_COMPLETER) + "\n:::\n\n"
    r += "::: {.abstract lang=\"en\"}\n**Abstract.** " + TO_PROVIDE + "\n:::\n\n"
    r += "::: {.keywords lang=\"en\"}\n**Keywords.** " + TO_PROVIDE + "\n:::\n\n"
    return r

LABELS = re.compile(r'^(\.?\**\s*(Résumé( long)?|Français|Abstract)\s*\**\.?\s*:?)$', re.I)
STOP = re.compile(r'^(\**\s*(Bibliographie|Références|Références bibliographiques)\b|#)', re.I)

def court(paras_src, k):
    paras, n = [], 0
    for p in paras_src:
        p = re.sub(r'^>\s?', '', p, flags=re.M).strip()
        if not p or p in (' ',) or LABELS.match(p): continue
        if STOP.match(p):
            if paras: break
            else: continue
        paras.append(p); n += len(p.split())
        if n >= 150: break
    return paras

def split_paras(t): return [p for p in re.split(r'\n\s*\n', t)]

HEAD = {  # (regex sur la ligne entière, niveau, remplacement éventuel)
 "01-ben-amor": [(r"Introduction|Du génératif à l'agentique dans un contexte d'accélération|Cognition contextualisée et principes de redevabilité|Design de l'intelligence en situation|Enquêtes, résultats et discussions|Conclusion", 2)],
 "02-blanes": [(r"Introduction|Un cadre cognitif pour penser l\\?'intelligence à l\\?'espacentre|Quand la cognition située s'incarne : trajectoires, flux et frictions|Le labyrinthe cognitif : vers un design éthique de l'intelligence|Épilogue : l\\?'écho de l\\?'Intelligence Artificielle", 2),
               (r"Comprendre la cognition humaine.*|Les limites des modèles classiques.*|L\\?'espacentre : un cadre alternatif.*|Agir sans apprentissage.*|Auto-organisation, mémoire.*|Frictions créatives et émotions|Réévaluer les cadres.*|Intelligence située et interaction.*|Le labyrinthe comme espace.*|Une éthique située et relationnelle.*", 3)],
 "03-bonu": [(r"Introduction|Méthodologie|Analyse|Conclusions et perspectives", 2), (r"La « zone d'attente »|La « file d'attente »|Les deux temporalités de l'écran", 3)],
 "05-duque-buitrago": [(r"Problématique|Methodologie|Introduction|Conclusion", 2)],
 "09-noy": [(r"Introduction|Conclusion", 2), (r"\*\*\d\.\s*\*\*\s*\*\*.*\*\*|\*\*\d\. .*\*\*", 2), (r"Autres Ressources", 3)],
 "10-pequignot": [(r"Introduction|Conclusion", 2)],
 "11-perea": [(r"Introduction|\d\\\. .*", 2), (r"\d\.\d\. .*", 3), (r"\d\.\d\.\d\. .*|Construction du modèle|Activation du modèle en interaction", 4)],
}
CHOQUET = [(r"> Introduction\s*", "## Introduction"),
           (r"> 1\\\. Management et IA responsable\s:\squelle compatibilité\s?\?", "## 1. Management et IA responsable : quelle compatibilité ?"),
           (r"> 1\\\. \*\*\*Cadre conceptuel\s: (.*)\*\*\*", r"## 2. Cadre conceptuel : \1"),
           (r"> \*\*\*1\. Méthodologie\s: (.*)\*\*\*", r"## 3. Méthodologie : \1"),
           (r"> 1\\\. \*\*\*Principaux résultats\*\*\*", "## 4. Principaux résultats"),
           (r"> 5 - Discussions", "## 5. Discussions")]

def plain(s): return re.sub(r'\*+|\\(?=[\'.])', '', s).strip()

def traiter(k, t):
    t = t.replace(' \n', '\n')
    t = re.sub(r'(?m)^[ \t ]+$', '', t)
    t = re.sub(r'(?m)^</?div>\s*$', '', t)
    # texte barré (corrections en cours) : retiré
    for m in re.findall(r'~~[^~]+~~', t): log(k, f"Texte barré retiré : « {m.strip('~')} »")
    t = re.sub(r'\s?~~[^~]+~~', '', t)
    # Résumé de la proposition -> format 01D.12
    if "## Résumé {.unnumbered .resume}" in t:
        pre, rest = t.split("## Résumé {.unnumbered .resume}\n", 1)
        if "## Article {.unnumbered .hidden-heading}" in rest:
            res, art = rest.split("## Article {.unnumbered .hidden-heading}\n", 1)
        else:
            res, art = rest, ""
        open(f"{ARCH}/{k}.md", "w").write(res.strip() + "\n")
        mc = None
        m = re.search(r'::: \{\.motscles\}\n\*\*Mots-clés\*\* : (.*)\n:::\n\n', pre)
        if m: mc = m.group(1); pre = pre.replace(m.group(0), '')
        if k == "12-sauvage":
            # pas d'article : la proposition tient lieu de texte en attendant la version complète
            body_res = court(split_paras(res), k)
            art = re.sub(r'(?m)^>\s?', '', res)
            art = re.sub(r'(?m)^Français\s*$', '', art)
            log(k, "Le fichier ne contient que la proposition : elle est conservée comme texte provisoire.")
        else:
            body_res = court(split_paras(res), k)
        if k == "03-bonu":
            m = re.search(r'\n(SAMU, Interaction, Objets Sonores, Organisation, Écologie de l\'action)\n', art)
            if m: mc = m.group(1)
            art = art[art.index("\nIntroduction\n"):]
            log(k, "Bloc de titre anonymisé (« Auteur1 », « Auteur2 ») et résumé répétés en tête d'article retirés ; mots-clés repris.")
        if k == "04-choquet":
            art = re.sub(r'^\s*Management responsable et intelligences multiples :\s*\n\s*\nQuels apports du design science \?\s*\n', '\n', art)
        t = pre + bloc_resume(body_res, mc) + art
        log(k, f"Résumé de la proposition ({len(res.split())} mots) archivé dans archives/propositions/{k}.md ; résumé court conservé ({sum(len(p.split()) for p in body_res)} mots, à valider par l'auteur).")
    elif k in ("10-pequignot", "13-szoniecky"):
        h, b = t.split("\n:::\n\n", 1)
        t = h + "\n:::\n\n" + bloc_resume([A_COMPLETER]) + b
        log(k, "Aucun résumé dans le fichier : emplacements ajoutés.")
    # intertitres
    lines = t.split("\n")
    for i, l in enumerate(lines):
        s = l.strip()
        for rx, lvl in HEAD.get(k, []):
            if re.fullmatch(rx, s):
                new = "#" * lvl + " " + plain(s).replace("Methodologie", "Méthodologie")
                lines[i] = new + " {.unnumbered}"; break
        if k == "04-choquet":
            for rx, rep in CHOQUET:
                if re.fullmatch(rx, s):
                    lines[i] = re.sub(rx, rep, s) + " {.unnumbered}"; log(k, f"Intertitre renuméroté : {lines[i]}")
        if k in ("06-ellouze", "08-mace"):
            m = re.fullmatch(r'(\d)\.\s+\**(.+?)\**', s)
            if m and len(s) < 120 and not m.group(2).lower().startswith("références"):
                lines[i] = f"## {m.group(1)}. {plain(m.group(2))} {{.unnumbered}}"
            elif m and m.group(2).lower().startswith("références"):
                lines[i] = "Bibliographie"
        if k == "07-lacombe" and s.startswith("##"):
            lines[i] = re.sub(r'\*\*', '', l).rstrip() + ("" if "{" in l else " {.unnumbered}")
    t = "\n".join(lines)
    # bibliographie
    t, n = re.subn(r'(?m)^\**\s*(Bibliographie|Références bibliographiques|Références)\s*:?\s*\**\s*(\{[^}]*\})?\s*$', '## Bibliographie {.unnumbered .bibliographie}', t)
    t, n2 = re.subn(r'(?m)^#+ Bibliographie.*$', '## Bibliographie {.unnumbered .bibliographie}', t); n += n2
    if n == 0 and k not in ("00-introduction",): log(k, "⚠ Aucune bibliographie trouvée.")
    # mentions de travail à ne pas imprimer
    for pat in [r"\*\*Les références anonymisées seront rétablies après l'évaluation en double aveugle\.\*\*",
                r"> \*\*Nous rappellons que ceci est une version non totalement finalisée de l\\'article\.\*\*"]:
        m = re.search(pat, t)
        if m:
            t = t.replace(m.group(0), "<!-- " + m.group(0) + " -->"); log(k, f"⚠ Mention masquée à l'impression : {plain(m.group(0))}")
    # légendes : « Figure N … » juste après une image
    def cap(m):
        img, legend = m.group(1), plain(m.group(3))
        return f"![{legend}]{img}"
    t = re.sub(r'!\[\]((?:\([^)]*\))(?:\{[^}]*\})?)\s*\n\s*\n?((\**Figure\s*\d+[^\n]*)\n)', lambda m: cap(m) + "\n", t)
    # apostrophes et espaces
    t = t.replace("\\'", "’")
    t = re.sub(r"(?<=[A-Za-zÀ-ÿ])'(?=[A-Za-zÀ-ÿ])", "’", t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t

for f in sorted(os.listdir(CH)):
    if not f.endswith(".qmd"): continue
    k = f[:-4]; p = f"{CH}/{f}"
    if k == "13-szoniecky" and GH:
        src = open(f"{GH}/szo.qmd").read()
        body = re.sub(r'^---\n.*?\n---\n', '', src, flags=re.S)
        body = re.sub(r'^# .*\n', '', body.lstrip(), count=1)
        body = body.replace("](images/", "](images/13-szoniecky/")
        body = re.sub(r'\[\^(\w+)\]', r'[^13-\1]', body)
        os.makedirs(f"{CH}/images/13-szoniecky", exist_ok=True)
        for im in os.listdir(f"{GH}/images"): shutil.copy(f"{GH}/images/{im}", f"{CH}/images/13-szoniecky/{im}")
        head = "# Habiter les écosystèmes hybrides : design des intelligences collectives, artificielles et environnementales\n\n::: {.auteurs}\nSamuel SZONIECKY et Khaldoun ZREIK\n:::\n\n"
        t = head + bloc_resume([A_COMPLETER]) + body.rstrip() + "\n\n## Bibliographie {.unnumbered .bibliographie}\n\n::: {#refs}\n:::\n"
        log(k, "Source remplacée par HabiterEcosystemesHybrides.qmd (dépôt GitHub samszo/publications) : la conversion .odt perdait les formules, le code et les figures. Citations Pandoc et references.bib conservées.")
        open(p, "w").write(t); continue
    contenu = open(p).read(); open(p, "w").write(traiter(k, contenu))

# --- Orthographe : corrections relevées avec hunspell (fr + en) puis vérifiées une à une ---
ORTHO = {
 "04-choquet": [("expériencielle", "expérientielle"), ("l’Ethique", "l’Éthique"), ("rappellons", "rappelons")],
 "05-duque-buitrago": [("interactionelles", "interactionnelles"), ("opérationaliser", "opérationnaliser")],
 "06-ellouze": [("s’appuye", "s’appuie")],
 "07-lacombe": [("tous deux debouts", "tous deux debout")],
 "08-mace": [("développment", "développement")],
 "13-szoniecky": [("infromationnels", "informationnels"), ("l’expériementation", "l’expérimentation"), ("l'expériementation", "l'expérimentation"), ("reflexivité", "réflexivité")],
}
for f in sorted(os.listdir(CH)):
    if not f.endswith(".qmd"): continue
    k = f[:-4]; p = f"{CH}/{f}"; t = open(p).read()
    n = t.count("\u00ad")
    if n: t = t.replace("\u00ad", ""); log(k, f"{n} césure(s) conditionnelle(s) invisible(s) retirée(s).")
    for a, b in ORTHO.get(k, []):
        c = t.count(a)
        if c: t = t.replace(a, b); log(k, f"Orthographe : « {a} » → « {b} » ({c}×)")
    open(p, "w").write(t)

with open(f"{OUT}/journal_harmonisation.md", "w") as j:
    j.write("# Journal d'harmonisation (étape 2)\n\nInterventions de mise en forme. Le fond des textes n'est pas modifié.\n")
    for k in sorted(journal):
        j.write(f"\n## {k}\n\n" + "\n".join(f"- {m}" for m in journal[k]) + "\n")
print(open(f"{OUT}/journal_harmonisation.md").read())
