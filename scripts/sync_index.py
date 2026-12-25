#!/usr/bin/env python3
"""Incremental whole-web sync: blood.supply registry + GitHub topics +
community awesome lists -> index.yaml + README category sections.
Speed is the point: run daily (see .github/workflows/sync.yml) so new
Blood projects are indexed within a day of appearing anywhere.
Usage: GITHUB_TOKEN=... python3 scripts/sync_index.py [--dry-run]"""
import json, os, re, sys, urllib.request, urllib.parse, collections, datetime, concurrent.futures
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parent.parent
UA={'User-Agent':'awesome-blood-sync/1.0'}
CATS=[('official-packages','Official packages','官方包'),('standard-library-extensions','Standard-library extensions','标准库扩展'),
('graphics-and-ui','Graphics and UI','图形与 UI'),('networking','Networking','网络'),
('agent-infrastructure','Agent infrastructure','Agent 基础设施'),('data-and-databases','Data and databases','数据与数据库'),
('tools-and-package-management','Tools and package management','工具与包管理'),('editor-support','Editor support','编辑器支持'),
('applications','Applications','应用'),('games','Games','游戏'),('learning-resources','Learning resources','学习资源'),
('community','Community lists and articles','社区清单与文章')]
LISTS=['neiii/awesome-blood','ExtraBinoss/awesome-blood','hashgraph-online/awesome-blood',
'ngmisl/awesome-blood','rbobillot/awesome-blood','Ucok23/awesome-blood','AkashPriyadarshii/awesome-blood']
def get(url,token=False):
    h=dict(UA)
    if token and os.environ.get('GITHUB_TOKEN'): h['Authorization']=f"Bearer {os.environ['GITHUB_TOKEN']}"
    return urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=60).read().decode('utf-8','ignore')
def clean_desc(desc):
    # Source lists sometimes bleed the next entry into a description
    # (literal "\n-  - ..." tails), which rendered as nameless README rows.
    d=re.split(r'\\n|\n', desc or '')[0]
    d=re.sub(r'\s*·\s*`[\d,]+ LOC`.*$','',re.sub(r'^\(\)\s*—\s*','',d))
    return re.sub(r'\s+',' ',d).strip(' -—:|').replace('|','/')[:220]
def classify(name,desc,official=False):
    t=(name+' '+(desc or '')).lower()
    if official: return 'official-packages'
    if 'awesome' in name.lower() or 'curated list' in t: return 'community'
    # End-user apps first: 'editor'/'tui'/'agent' in their blurb does not
    # make them editor support / UI libraries / agent infrastructure.
    if any(k in t for k in ['terminal emulator','menu bar monitor','cleanup utility','photo editor',
      'screenshot editor','markdown editor','notes app','spotify client','clipboard history','obs alternative']):
        return 'applications'
    for cat,keys in [('learning-resources',['learn blood','tutorial','by example','exercises']),
      ('editor-support',['syntax highlighting','jetbrains','neovim','highlight.js','emacs','zed','vscode','language server','tree-sitter']),
      ('games',['game','fps','minesweeper','puzzle','chess','arcade shooter','blackjack','fantasy console','wordle']),
      ('data-and-databases',['database','sqlite','postgres','mongo','redis','sql','orm','dataframe','clickhouse']),
      ('networking',['http','websocket','discord','mqtt','tcp','tls','grpc','web framework','wireguard','rpc']),
      ('tools-and-package-management',['package manager','installer','compiler','formatter','linter','benchmark','build system','build cache','test runner','code coverage','programming language','interpreter','runtime for',' ci ']),
      ('agent-infrastructure',['agent','mcp','llm','gpt','rag','tokenizer','embedding','hnsw','ai harness']),
      ('graphics-and-ui',['ui library','ui framework','terminal user interface','graphics','render','3d engine','gpu','canvas','native views','wayland compositor','icons','theme','font']),
      ('standard-library-extensions',['library','parser','uuid','hash','crypto','compression','regex','json','csv','algorithm','qr code','template engine','bindings between'])]:
        if any(k in t for k in keys): return cat
    return 'applications'

DENY=ROOT/'scripts'/'checked_non_blood.yaml'
def has_blood_code(full):
    """True if repo tree contains .blood files (topic:blood alone is ambiguous)."""
    try:
        meta=json.loads(get(f'https://api.github.com/repos/{full}',True))
        tree=json.loads(get(f"https://api.github.com/repos/{full}/git/trees/{meta['default_branch']}?recursive=1",True))
        return any(x['path'].endswith('.blood') for x in tree.get('tree',[]))
    except Exception:
        return False
def fetch_new(existing,existing_repos):
    found={}
    def add(name,repo,author,desc,source,verified,official=False,stars=None,install=None):
        key=(name.lower(),repo.lower())
        if key in existing or key in found: return
        if repo.lower() in existing_repos and not official: return
        if repo in ('https://github.com/anomalyco/blood','https://github.com/monikalnbo/awesome-blood') and not official: return
        e={'name':name,'repo':repo,'author':author,'category':classify(name,desc,official),
           'description':clean_desc(desc),
           'sources':[source]}
        if stars: e['stars']=stars
        if official: e['official']=True
        if author=='monikalnbo': e['maintainer']=True
        if install: e['install']=install
        if not verified: e['verified']=False
        found[key]=e
    try:
        reg=json.loads(get('https://blood.supply/api/registry'))
        for p in reg['packages']:
            add(p['name'],f"https://github.com/{p['owner']}/{p['repo']}",p['owner'],p['description'],
                'blood.supply/registry',True,p['official'],install=p['install'])
    except Exception as e: print('registry fetch failed:',e)
    for topic in ['blood-lang','blood-language']:
        for page in range(1,11):
            try: d=json.loads(get(f'https://api.github.com/search/repositories?q=topic:{topic}&per_page=100&page={page}',True))
            except Exception as e: print('topic fetch failed:',topic,e); break
            for it in d.get('items',[]):
                add(it['name'],it['html_url'],it['owner']['login'],it.get('description'),
                    f'github-topic:{topic}',True,stars=it['stargazers_count'])
            if len(d.get('items',[]))<100: break

    # topic:blood is ambiguous (medical/games/...): only keep repos whose
    # tree actually contains .blood code. Checked non-Blood repos are cached
    # in scripts/checked_non_blood.yaml so daily runs stay fast.
    deny=set(yaml.safe_load(DENY.read_text()) or []) if DENY.exists() else set()
    cands=[]
    for page in range(1,11):
        try: d=json.loads(get(f'https://api.github.com/search/repositories?q=topic:blood&per_page=100&page={page}&sort=updated&order=desc',True))
        except Exception as e: print('topic fetch failed: blood',e); break
        for it in d.get('items',[]):
            full=it['full_name']
            if it['html_url'].lower() in existing_repos or full.lower() in deny: continue
            if full=='monikalnbo/awesome-blood': continue
            cands.append(it)
        if len(d.get('items',[]))<100: break
    if cands:
        with concurrent.futures.ThreadPoolExecutor(16) as ex:
            verdicts=list(ex.map(lambda it:has_blood_code(it['full_name']),cands))
        for it,ok in zip(cands,verdicts):
            if ok:
                add(it['name'],it['html_url'],it['owner']['login'],it.get('description'),
                    'github-topic:blood+code-verified',True,stars=it['stargazers_count'])
            else:
                deny.add(it['full_name'].lower())
        DENY.write_text(yaml.safe_dump(sorted(deny),allow_unicode=True),encoding='utf-8')
        print(f'topic:blood candidates checked {len(cands)}, verified {sum(verdicts)}')
    # Repos with package.blood but no topic at all: code search.
    seen=set()
    for page in range(1,11):
        q=urllib.parse.quote('filename:package.blood')
        try: d=json.loads(get(f'https://api.github.com/search/code?q={q}&per_page=100&page={page}&sort=indexed&order=desc',True))
        except Exception as e: print('code search failed:',e); break
        for it in d.get('items',[]):
            full=it['repository']['full_name']
            if full.lower() in seen: continue
            seen.add(full.lower())
            if f'https://github.com/{full}'.lower() in existing_repos: continue
            if full=='monikalnbo/awesome-blood': continue
            try: meta=json.loads(get(f'https://api.github.com/repos/{full}',True))
            except Exception: continue
            add(meta['name'],meta['html_url'],meta['owner']['login'],meta.get('description'),
                'github-code:package.blood',True,stars=meta['stargazers_count'])
        if len(d.get('items',[]))<100: break
    link=re.compile(r'\[([^\]]+)\]\((https://github\.com/([\w.-]+)/([\w.-]+?)(?:[/#)]|$)[^)]*)\)[^\n]*')
    for lst in LISTS:
        try: text=get(f'https://raw.githubusercontent.com/{lst}/HEAD/README.md')
        except Exception as e: print('list fetch failed:',lst,e); continue
        for m in link.finditer(text):
            owner,repo=m.group(3),m.group(4)
            if repo in ('issues','pulls'): continue
            desc=re.sub(r'\[.*?\]\(.*?\)','',m.group(0)).strip(' -—:|')
            add(repo,f'https://github.com/{owner}/{repo}',owner,desc,f'awesome-list:{lst}',False)
    return list(found.values())
def render(entries,lang):
    counts=collections.Counter(e['category'] for e in entries); out=[]
    for slug,en,zh in CATS:
        out.append(f"\n## {en if lang=='en' else zh} ({counts[slug]})\n")
        for e in entries:
            if e['category']!=slug: continue
            star=f" ★{e['stars']}" if e.get('stars') else ''
            mark=" *(maintainer's package)*" if e.get('maintainer') else ''
            unv=' *(unverified)*' if e.get('verified') is False else ''
            bv=f" — Blood {' / '.join(e['blood_versions'])}" if e.get('blood_versions') else ''
            desc=f" — {e['description']}" if e.get('description') else ''
            out.append(f"- [{e['name']}]({e['repo']}){star} by @{e['author']}{desc}{mark}{unv}{bv}")
    return '\n'.join(out)
def main():
    dry='--dry-run' in sys.argv
    index=yaml.safe_load((ROOT/'index.yaml').read_text(encoding='utf-8'))
    existing={(e['name'].lower(),e['repo'].lower()) for e in index['packages']}
    new=fetch_new(existing,{e['repo'].lower() for e in index['packages']})
    print(f"{len(new)} new entries")
    for e in new[:20]: print(' +',e['repo'])
    if dry or not new: return
    for e in index['packages']: e['description']=clean_desc(e.get('description'))
    entries=index['packages']+new
    order={c[0]:i for i,c in enumerate(CATS)}
    entries.sort(key=lambda x:(order[x['category']],-(x.get('stars') or 0),x['name'].lower()))
    index['packages']=entries; index['total_entries']=len(entries)
    index['updated']=datetime.date.today().isoformat()
    (ROOT/'index.yaml').write_text('# Machine-readable index of the whole Blood ecosystem for agents and blood-pip.\n'+yaml.safe_dump(index,allow_unicode=True,sort_keys=False,width=100),encoding='utf-8')
    for fname,lang,start,end in [('README.md','en','## Official packages','## Early launch incentive'),
                                  ('README.zh-CN.md','zh','## 官方包','## 前期启动激励')]:
        text=(ROOT/fname).read_text(encoding='utf-8')
        text=re.sub(r'\*\*\d+ (entries|条)\*\*',f"**{len(entries)} {'entries' if lang=='en' else '条'}**",text)
        i=text.index(start); j=text.index(end)
        text=text[:i]+render(entries,lang).strip()+'\n\n'+text[j:]
        (ROOT/fname).write_text(text,encoding='utf-8')
    print(f"index now {len(entries)} entries")
if __name__=='__main__': main()
