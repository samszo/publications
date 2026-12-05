import json, urllib.request, urllib.parse, concurrent.futures, re, sys
d = json.load(open('/tmp/claude-0/refs.json'))
import ssl, os
CTX = ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE','/root/.ccr/ca-bundle.crt'))
urllib.request.install_opener(urllib.request.build_opener(urllib.request.ProxyHandler(), urllib.request.HTTPSHandler(context=CTX)))
UA = {'User-Agent': 'Mozilla/5.0 (verification bibliographique)'}
def doi_ok(doi):
    try:
        r = urllib.request.urlopen(urllib.request.Request('https://doi.org/api/handles/' + urllib.parse.quote(doi, safe='/'), headers=UA), timeout=20)
        return json.load(r).get('responseCode') == 1, ''
    except urllib.error.HTTPError as e: return False, f'HTTP {e.code}'
    except Exception as e: return None, type(e).__name__
def url_ok(u):
    for meth in ('HEAD', 'GET'):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA, method=meth), timeout=20)
            return r.status < 400, str(r.status)
        except urllib.error.HTTPError as e:
            if meth == 'GET': return (False if e.code in (404, 410) else None), f'HTTP {e.code}'
        except Exception as e:
            if meth == 'GET': return None, type(e).__name__
jobs = []
for k, v in d.items():
    if not v: continue
    jobs += [(k, 'doi', x) for x in v['dois']] + [(k, 'url', x) for x in v['urls']]
res = {}
with concurrent.futures.ThreadPoolExecutor(16) as ex:
    futs = {ex.submit(doi_ok if t == 'doi' else url_ok, x): (k, t, x) for k, t, x in jobs}
    for f in concurrent.futures.as_completed(futs):
        k, t, x = futs[f]; ok, info = f.result(); res.setdefault(k, []).append((t, x, ok, info))
json.dump(res, open('/tmp/claude-0/liens.json', 'w'), ensure_ascii=False, indent=1)
for k in sorted(res):
    bad = [r for r in res[k] if r[2] is False]; unk = [r for r in res[k] if r[2] is None]
    print(k, len(res[k]), 'liens ;', len(bad), 'cassés ;', len(unk), 'injoignables'); [print('   ✗', r[0], r[1][:100], r[3]) for r in bad]; [print('   ?', r[0], r[1][:100], r[3]) for r in unk]
