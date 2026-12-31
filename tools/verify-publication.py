#!/usr/bin/env python3
"""Validate rendered editorial output and all local links without network writes."""
import argparse, hashlib, json, pathlib, re, sys, urllib.parse, xml.etree.ElementTree as ET
import yaml
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument('--site', required=True)
args = parser.parse_args()
OUT = pathlib.Path(args.site).resolve()
failures, assertions = [], 0
def check(ok, message):
    global assertions
    assertions += 1
    if not ok: failures.append(message)
def target(url):
    path=OUT / urllib.parse.unquote(url.lstrip('/'))
    return path/'index.html' if url.endswith('/') or path.is_dir() else path
def front(path):
    s=path.read_text();m=re.match(r'^---\n(.*?)\n---\n',s,re.S)
    if not m: raise ValueError(f'No front matter: {path}')
    return yaml.safe_load(m[1]),s[m.end():]
required=['title','description','slug','date','revised','version','author','content_type','format','topics','tools','platforms','artifact_types','filesystems','methods','use_cases','level','version_scope','execution_status','prerequisites','related','content_sha256']
posts=[]
for path in sorted((ROOT/'_posts').glob('*.md')):
    data,body=front(path);posts.append(data)
    for key in required: check(key in data,f'{path.name}: missing {key}')
    check(data.get('content_sha256')==hashlib.sha256(body.encode()).hexdigest(),f'{path.name}: body stamp mismatch')
    check(len(re.findall(r'\b[\w-]+\b',body))>=800,f'{path.name}: expected substantial article')
    check('https://' in body,f'{path.name}: no source links')
    url='/writing/'+data['slug']+'/'
    check(target(url).exists(),f'{url}: not rendered')
    if not target(url).exists(): continue
    doc=BeautifulSoup(target(url).read_text(),'html.parser')
    check(len(doc.select('h1'))==1,f'{url}: h1 count')
    check(doc.h1.get_text(strip=True)==data['title'],f'{url}: title mismatch')
    canonical=doc.select_one('link[rel=canonical]')
    check(canonical and canonical.get('href')=='https://forensics.wirewalk.com'+url,f'{url}: canonical mismatch')
    check(doc.select_one('meta[name=description]').get('content')==data['description'],f'{url}: description mismatch')
    schemas=[]
    for s in doc.select('script[type="application/ld+json"]'):
        try:schemas.append(json.loads(s.string or s.get_text()))
        except Exception as e:failures.append(f'{url}: invalid schema {e}')
    articles=[s for s in schemas if s.get('@type')=='TechArticle']
    check(len(articles)==1,f'{url}: missing/duplicate TechArticle')
    if articles:
        a=articles[0];check(a['headline']==data['title'] and a['url']=='https://forensics.wirewalk.com'+url,f'{url}: schema identity')
        check(a['author']['name']==data['author'] and a['author']['@type']=='Organization',f'{url}: author schema')
        check(a['datePublished'].startswith(str(data['date'])[:10]) and a['dateModified'][:10]==str(data['revised'])[:10],f'{url}: date schema')
    check(len(doc.select('.pub-related li a'))==len(data['related']),f'{url}: related links unresolved')
    check('estate-traffic.js' in str(doc),f'{url}: existing first-party script missing')
    check('src-fields.js' in str(doc),f'{url}: existing acquisition script missing')
    check(bool(doc.select_one('.eband a[href*="/emergency"]')),f'{url}: emergency route missing')
catalog=json.loads((OUT/'writing/catalog.json').read_text())
check(len(catalog)==len(posts),'catalog/source count mismatch')
check(len({p['url'] for p in catalog})==len(posts),'duplicate article canonicals')
for url in ['/writing/','/writing/topics/','/writing/matrix/','/writing/editorial-method/','/learn/','/writing/archive/']:
    check(target(url).exists(),f'{url}: missing hub')
    if target(url).exists():
        doc=BeautifulSoup(target(url).read_text(),'html.parser')
        check(len(doc.select('h1'))==1,f'{url}: h1 count')
        check(bool(doc.select('a[href="/writing/"]')),f'{url}: hub navigation missing')
feed=ET.parse(OUT/'feed.xml');ns={'a':'http://www.w3.org/2005/Atom'}
entries=feed.findall('a:entry',ns);check(len(entries)==min(50,len(posts)),'feed entries mismatch')
sitemap=ET.parse(OUT/'sitemap.xml');locations={x.text for x in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
for p in posts:check('https://forensics.wirewalk.com/writing/'+p['slug']+'/' in locations,p['slug']+': missing sitemap')
link_count=0; html_files=list(OUT.rglob('*.html')); parsed={p:BeautifulSoup(p.read_text(),'html.parser') for p in html_files}
for path,doc in parsed.items():
    relative=path.relative_to(OUT).as_posix();base='/'+relative
    if base.endswith('index.html'):base=base[:-10]
    for node in doc.select('[href], [src]'):
        raw=node.get('href') or node.get('src') or ''
        if raw.startswith(('mailto:','tel:','data:','javascript:')):continue
        u=urllib.parse.urlsplit(urllib.parse.urljoin('https://forensics.wirewalk.com'+base,raw))
        if u.netloc!='forensics.wirewalk.com':continue
        link_count+=1;t=target(u.path)
        check(t.exists(),f'{relative}: missing target {raw}')
        if u.path in ['/writing/','/writing/matrix/'] and u.fragment and '=' in u.fragment:
            state=dict(urllib.parse.parse_qsl(u.fragment))
            for field,value in state.items():
                check(field in ['q','sort','page','topics','tools','platforms','level','content_type','artifact_types','filesystems','methods','use_cases','format'],f'{relative}: unknown search-state field {field}')
                if field not in ['q','sort','page']:
                    check(any(value in (r.get(field) if isinstance(r.get(field),list) else [r.get(field)]) for r in catalog),f'{relative}: unknown search-state value {raw}')
            continue
        if u.fragment and t in parsed:
            ident=urllib.parse.unquote(u.fragment)
            check(bool(parsed[t].find(id=ident) or parsed[t].find(attrs={'name':ident})),f'{relative}: missing fragment {raw}')
check(target('/assets/resources/preservation-record.csv').exists(),'missing preservation worksheet')
check(target('/assets/resources/apfs-preservation-worksheet.csv').exists(),'missing APFS worksheet')
print(f'Article sources: {len(posts)}; catalog: {len(catalog)}; feed: {len(entries)}')
print(f'Rendered HTML files: {len(html_files)}; internal references checked: {link_count}; assertions: {assertions}')
if failures:
    print(f'FAIL: {len(failures)} issues')
    for failure in failures:print('  '+failure)
    sys.exit(1)
print('PASS: article metadata, source stamps, canonical/schema dates, related links, hubs, feed, sitemap and all local links/fragments')
