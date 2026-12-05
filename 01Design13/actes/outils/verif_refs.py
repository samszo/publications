"""Étape 3 : vérification des références (citations ↔ bibliographie, DOI, URL)."""
import re, os, sys, json, unicodedata, concurrent.futures, urllib.request, urllib.error, ssl
OUT = sys.argv[1]; CH = f"{OUT}/chapitres"
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
CAP = r"[A-ZÀ-Ý][\wÀ-ÿ’'\-]+"
data = {}
for f in sorted(os.listdir(CH)):
    if not f.endswith('.qmd') or f.startswith('00') or f.startswith('13'): continue
    k = f[:-4]; t = open(f"{CH}/{f}").read()
    t = re.sub(r'::: \{\.resume\}.*?:::\n', '', t, flags=re.S)
    if '## Bibliographie' not in t: data[k] = None; continue
    body, bib = t.split('## Bibliographie', 1)
    body = re.sub(r'(?m)^\[\^[^\]]+\]:.*$', lambda m: m.group(0), body)
    bibtxt = re.sub(r'(?m)^\[\^[^\]]+\]:.*$', '', bib.split('\n',1)[1])   # notes de bas de page hors bibliographie
    bibtxt = re.sub(r'(?m)^>\s*·?\s*', '', bibtxt)
    raw = re.split(r'\n\s*\n|\n(?=\s{0,3}(?:-|\d+\.)\s+)', bibtxt)
    entries = [re.sub(r'^\s*(-|·|\d+\.)\s+', '', e).strip() for e in raw if len(e.strip()) > 25 and not e.strip().startswith('#')]
    ents = []
    for e in entries:
        pe = re.sub(r'[*\\]', '', e)
        m = re.match(r'\s*(?:\[)?([^\s,.(]+(?:[- ][A-ZÀ-Ý][^\s,.(]+)?)', pe)
        y = re.search(r'\b(1[5-9]\d\d|20[0-2]\d)[a-z]?\b', pe)
        ents.append({'txt': e, 'auteur': norm(m.group(1)) if m else '', 'annee': y.group(0) if y else None})
    # citations dans le texte : (Nom, 2020), Nom (2020), (Nom et al., 2020 ; Autre 2019)
    cites = set()
    clean = re.sub(r'\[\^[^\]]*\]|https?://\S+', '', body)
    for m in re.finditer(r'\(([^()]*?\b(?:1[5-9]\d\d|20[0-2]\d)[a-z]?[^()]*)\)', clean):
        for part in re.split(r';', m.group(1)):
            for a, y in re.findall(rf'({CAP})(?:\s+(?:et al\.?|et alii|&\s*{CAP}|et\s+{CAP}))?,?\s*(?:\[\d+\]\s*)?(1[5-9]\d\d|20[0-2]\d)', part):
                cites.add((a, y))
    for a, y in re.findall(rf'({CAP})(?:\s+(?:et al\.?|&\s*{CAP}|et\s+{CAP}))?\s*\((1[5-9]\d\d|20[0-2]\d)[a-z]?', clean):
        cites.add((a, y))
    stop = {'En','Le','La','Les','Dans','Depuis','Selon','Voir','Cf','Au','Entre','Avant','Après','Mars','Juin','Janvier','Octobre','Novembre','Septembre','Décembre','Avril','Mai','Juillet','Août','Février','Source','Figure','Tableau','ORE','IA','Loi','Article','Ibid'}
    cites = {(a, y) for a, y in cites if a not in stop and len(a) > 2}
    manquantes = sorted({(a, y) for a, y in cites if not any(e['annee'] and e['annee'][:4] == y and (norm(a) in norm(e['txt'][:120])) for e in ents)})
    non_citees = [e for e in ents if e['annee'] and not any(c[1] == e['annee'][:4] and norm(c[0]) in norm(e['txt'][:120]) for c in cites)]
    dois = sorted(set(re.findall(r'10\.\d{4,9}/[^\s<>"\]\)*]+', bib)))
    dois = [d.rstrip('.,;') for d in dois]
    urls = sorted(set(u.rstrip('.,;>)*') for u in re.findall(r'https?://[^\s<>"\]\)*]+', bib) if 'doi.org' not in u))
    data[k] = {'n': len(ents), 'cites': len(cites), 'manquantes': manquantes, 'non_citees': [e['txt'][:160] for e in non_citees], 'dois': dois, 'urls': urls}
json.dump(data, open('/tmp/claude-0/refs.json', 'w'), ensure_ascii=False, indent=1)
for k, v in data.items():
    print(k, 'ABSENTE' if v is None else f"{v['n']} réf., {v['cites']} citations, {len(v['manquantes'])} citées absentes, {len(v['non_citees'])} non citées, {len(v['dois'])} DOI, {len(v['urls'])} URL")
