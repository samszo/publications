import re, sys, os, shutil, glob
L = sys.argv[1]
src, out = f"{L}/src", f"{L}/01D13"
os.makedirs(f"{out}/chapitres", exist_ok=True)
if os.path.isdir(f"{out}/chapitres/images"): shutil.rmtree(f"{out}/chapitres/images")
shutil.copytree(f"{src}/images", f"{out}/chapitres/images")

def esc(s): return s.replace('"', '\\"')
def clean_inline(s):
    s = re.sub(r"\*\*|\\(?=')", "", s); return s.strip()

def fix_images(t, k):
    t = t.replace(f"src/images/{k}/", f"images/{k}/")
    def w(m):
        attrs = m.group(1); mw = re.search(r'width="([\d.]+)cm"', attrs)
        if mw and float(mw.group(1)) <= 11: return '{width="%scm" fig-align="center"}' % mw.group(1)
        return '{width="100%" fig-align="center"}'
    return re.sub(r'\{(width="[^}]*)\}', w, t)

def fix_numerev_notes(t):
    # appels de note
    t = re.sub(r'\[\*?\\\[(\d+)\\\]\*?\]\(https://numerev\.com[^)]*#_ftn\1\)', r'[^\1]', t)
    # définitions : <div> [ ... _ftnrefN) texte </div>
    def d(m):
        n, body = m.group(1), m.group(2).strip()
        body = re.sub(r'^\*\s*', '', body); body = re.sub(r'\*$', '', body)
        return f'[^{n}]: {body}\n'
    t = re.sub(r'<div>\s*\[(?:\[\]\{#anchor[^}]*\})?\*?\\\[(\d+)\\\]\*?\]\(https://numerev\.com[^)]*#_ftnref\d+\)\*?(.*?)\n\s*</div>\n?', d, t, flags=re.S)
    return t

ordre = sorted(f for f in os.listdir(src) if f.endswith(".md"))
for f in ordre:
    k = f[:-3]; t = open(f"{src}/{f}").read()
    title, authors, kw = None, None, []
    if "\nPar **" in t:
        head, body = t.split("## Résumés", 1)
        lines = [l for l in head.split("\n") if l.strip()]
        pi = [i for i,l in enumerate(lines) if l.startswith("Par **")][0]
        authors = clean_inline(lines[pi][4:])
        title = clean_inline(lines[pi-1])
        kw = [re.sub(r'^\\\[FR\\\]','',l).strip() for l in lines[pi+1:] if l.startswith("\\[FR")]
        body = "## Résumé {.unnumbered .resume}\n" + body
        body = body.replace("\n## Article\n", "\n## Article {.unnumbered .hidden-heading}\n", 1)
        body = re.sub(r'^(<div>\s*\n)+', '', body)
    else:
        body = t
    if k == "00-introduction":
        title = "Introduction"; authors = authors or ""
        body = re.sub(r'^#\s.*\n', '', body, flags=re.M)
    elif k == "10-pequignot":
        title = "« Cueillir entre » : discrimination abductive, esthétique et intelligence"; authors = "Julien PEQUIGNOT"
        body = body.split("\n", 1)[1]
    elif k == "13-szoniecky":
        title = "Habiter les écosystèmes hybrides : design des intelligences collectives, artificielles et environnementales"
        authors = "Samuel SZONIECKY et Khaldoun ZREIK"
        body = re.sub(r'^Samuel Szoniecky\s*\n\s*\nKhaldoun Zreik\s*\n\s*\n.*?\n', '', body, count=1)
    body = re.sub(r'<p>\s*[-•]\s+', '<p>– ', body)  # tirets dans les cellules HTML
    body = fix_numerev_notes(body); body = fix_images(body, k)
    body = re.sub(r'\[\]\{#anchor[^}]*\}', '', body)
    if k == "13-szoniecky":
        body = body.replace("contribution^1^", "contribution[^1]", 1)
        body = re.sub(r'\n1 (Ce texte a été conçu)', r'\n[^1]: \1', body)
    # identifiants de notes uniques dans tout le livre
    body = re.sub(r'\[\^([^\]]+)\]', lambda m: f'[^{k[:2]}-{m.group(1)}]', body)
    # sauts de ligne forcés vides (« \\ » en début/fin de paragraphe)
    body = re.sub(r'(?m)^\\\s*$', '', body)
    body = re.sub(r'(?m)^\\(?=\S)', '', body)
    body = re.sub(r'\\\n\s*\n', '\n\n', body)
    body = re.sub(r'(\)|\})\\\n', r'\1\n\n', body)  # image suivie d'un saut de ligne forcé
    body = re.sub(r'\n{3,}', '\n\n', body)
    fm = f'# {title}\n\n'
    if authors: fm += f'::: {{.auteurs}}\n{authors}\n:::\n\n'
    if kw: fm += '::: {.motscles}\n**Mots-clés** : ' + ", ".join(kw) + '\n:::\n\n'
    open(f"{out}/chapitres/{k}.qmd", "w").write(fm + body.strip() + "\n")
    print(k, "|", title[:70], "|", authors)
