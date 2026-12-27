"""Build the static atlas. Only data are imported. Never import remote HTML code."""
import datetime as dt
import html
import json
import os
import re
import time
import urllib.parse as url
import urllib.request as request
from urllib.error import HTTPError
from pathlib import Path

SOURCE = 'https://electrochemical-desalination-atlas.pkchuhgdchbol.chatgpt.site/'
QUERIES = ['capacitive deionization','electrochemical desalination','electrodialysis wastewater',
           'membrane capacitive deionization granular electrode','desalination battery',
           'coal gasification slag desalination','electrosorption salt removal']
TOPICS = re.compile(r'capacitive deioni[sz]ation|electro[- ]?dialysis|electro[- ]?deioni[sz]ation|electrochemical (?:water )?desalination|desalination batter|(?:electrosorption|flow.electrode|gasification slag).*(?:desalination|salt removal|deioni[sz]ation)|(?:desalination|deioni[sz]ation).*electrosorption|\b[MF]?CDI\b.*desalination', re.I)
DOI = re.compile(r'10\.[0-9]{4,9}/[^\s<>"]{1,300}')
BLOCK = re.compile(r'<script type="application/json" id="knowledge-data">(.*?)</script>',re.S)
TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()

def check(ok):
    if not ok:
        raise ValueError("Invalid atlas data")

def get(address):
    req=request.Request(address,headers={'User-Agent':'ElectrochemicalDesalinationAtlas/1.0 (weekly literature index)'})
    with request.urlopen(req,timeout=25) as r:
        check(url.urlsplit(r.url).hostname==url.urlsplit(address).hostname)
        raw=r.read(9_000_001)
        check(len(raw)<=9_000_000)
        return raw.decode('utf-8')

def parse(text):
    match=BLOCK.search(text)
    check(match)
    payload=match[1]
    check(not re.search(r'libfile_|chatgpt\.com/library|sandbox:/|file://|localhost:|ghp_|github_pat_',payload,re.I))
    d=json.loads(payload)
    check(set(d) in [set('chapters sources figures locators monitor'.split()),set('chapters sources figures locators monitor feed'.split())])
    for rec in list(d['sources'].values())+list(d['figures'].values()):
        u=url.urlsplit(rec['url'])
        check(u.scheme=='https' and u.hostname and u.username is None)
    for f in d['figures'].values():
        if 'image' in f:
            check(re.fullmatch('data:image/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+',f['image']))
    dt.date.fromisoformat(d['monitor']['checked'])
    check(re.fullmatch(r'[0-9]+(?:\.[0-9]+)*',d['monitor']['edition']))
    for ch in d['chapters']:
        check(re.fullmatch('[a-zA-Z0-9_-]+',ch['id']))
        for n in ch['nodes']:
            check(n['name'] and n['description'] and n['refs'])
            check(all(k in d['sources'] for k in n['refs']) and all(k in d['figures'] for k in n['figs']))
    for item in d.get('feed',{}).get('items',[]):
        check(len(item)==4 and DOI.fullmatch(item[-1]))
    return d

def newer(d,base):
    def rank(x):
        return (x['monitor']['checked'],tuple(map(int,x['monitor']['edition'].split('.'))))
    if rank(d)<=rank(base):
        return False
    check(set(base['sources'])<=set(d['sources']))
    ch={c['id']:len(c['nodes']) for c in d['chapters']}
    check(all(ch.get(c['id'],-1)>=len(c['nodes']) for c in base['chapters']))
    return True

def clean(v):
    return ' '.join(re.sub(r'<[^>]*>',' ',html.unescape(v)).split())[:600]

def collect(d,old,fetch=get,delay=1.5):
    known={s.get('doi','').lower() for s in d['sources'].values()}
    titles={clean(s['title']).casefold() for s in d['sources'].values()}
    since=TODAY-dt.timedelta(days=90)
    recent={row[-1].lower():row for row in old.get('items',[]) if row[0]>=str(since) and row[-1].lower() not in known and row[1].casefold() not in titles}
    hits=0
    for query in QUERIES:
        params={'query.title':query,'filter':'type:journal-article,from-pub-date:'+str(since)+',until-pub-date:'+str(TODAY),'rows':60,'select':'DOI,title,container-title,published'}
        try:
            result=json.loads(fetch('https://api.crossref.org/works?'+url.urlencode(params)))
            items=result['message']['items']
            check(isinstance(items,list))
        except Exception as exc:
            print('::warning::Crossref query unavailable: '+query+' '+type(exc).__name__)
        else:
            hits+=1
            for paper in items:
                try:
                    title=clean(paper['title'][0])
                    doi=paper['DOI'].strip().lower()
                    date=dt.date(*paper['published']['date-parts'][0])
                    journal=clean(paper['container-title'][0])
                    if since<=date<=TODAY and DOI.fullmatch(doi) and TOPICS.search(title) and doi not in known and title.casefold() not in titles:
                        recent[doi]=[str(date),title,journal,doi]
                except (KeyError,IndexError,ValueError,TypeError,AttributeError):
                    continue
        time.sleep(delay)
    if not hits:
        return dict(old,notes='本轮检索未完成，保留上次结果')
    seen=set()
    rows=[]
    for row in sorted(recent.values(),reverse=True):
        if row[1].casefold() not in seen:
            rows.append(row)
            seen.add(row[1].casefold())
    return {'items':rows[:100],'checked':str(TODAY),'notes':f'近 90 天 · 完成 {hits}/{len(QUERIES)} 组查询 · 最多显示 100 条'}

def render(template,d):
    raw=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    page=BLOCK.sub(lambda m:m[0].replace(m[1],raw),template,count=1)
    check(parse(page)==d)
    return page

def main():
    template=Path('index.html').read_text(encoding='utf8')
    d=parse(template)
    old={'items':[],'checked':'','notes':'尚未执行检索'}
    if os.getenv('ATLAS_OFFLINE')!='1':
        base=os.environ['PAGES_URL'].rstrip('/')+'/'
        check(base.startswith('https://') and url.urlsplit(base).hostname.endswith('.github.io'))
        try:
            prior=parse(get(base))
        except HTTPError as exc:
            if exc.code!=404 or os.getenv('GITHUB_EVENT_NAME')=='schedule':
                raise
            print('First publication, no previous Pages version.')
        else:
            old=prior.get('feed',old)
            if newer(prior,d):
                d=prior
        try:
            source=parse(get(SOURCE))
            if newer(source,d):
                d=source
                print('Imported a newer reviewed edition from the public atlas.')
        except Exception as exc:
            print('::warning::No verified upstream refresh, keeping existing edition. '+type(exc).__name__)
        d['feed']=collect(d,old)
    dest=Path('dist')
    dest.mkdir(exist_ok=True)
    (dest/'index.html').write_text(render(template,d),encoding='utf8')
    print('Edition',d['monitor']['edition'],'candidate papers',len(d.get('feed',old)['items']))

if __name__=='__main__':
    main()
