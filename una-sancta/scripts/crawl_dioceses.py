#!/usr/bin/env python3
"""Discover Catholic parish/Mass pages from official bishops' conference directories.
Discovery only: no candidate is published as a verified parish or live event.
"""
import json, re, time, urllib.parse, urllib.robotparser
from collections import deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT = Path(__file__).resolve().parents[1]
SEEDS = json.loads((ROOT / "data" / "official-sources.json").read_text())
OUT = ROOT / "data" / "diocesan-review-queue.json"
MAX_PAGES, MAX_DEPTH, DELAY = 300, 2, 1.5
UA = "UnaSanctaResearchBot/0.1 (+https://semajlo.github.io/una-sancta/; contact site maintainer)"
KEYWORDS = re.compile(r"parish|church|mass|adoration|eucharist|liturgy|qurbana|diocese|eparchy|cathedral", re.I)
SCHEDULE = re.compile(r"mass|adoration|holy qurbana|divine liturgy|eucharist|parish", re.I)
robots, last_hit, visited, candidates = {}, {}, set(), {}
queue = deque()

class Parser(HTMLParser):
    def __init__(self):
        super().__init__(); self.in_title=False; self.title=[]; self.links=[]; self.text=[]; self.anchor=None
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=="title": self.in_title=True
        if tag=="a" and a.get("href"): self.anchor=[a["href"],[]]
    def handle_endtag(self, tag):
        if tag=="title": self.in_title=False
        if tag=="a" and self.anchor:
            self.links.append((self.anchor[0]," ".join(self.anchor[1]))); self.anchor=None
    def handle_data(self, data):
        s=" ".join(data.split())
        if not s:return
        if self.in_title:self.title.append(s)
        if self.anchor:self.anchor[1].append(s)
        self.text.append(s)

def host(url): return urllib.parse.urlparse(url).netloc.lower()
def allowed(url, hosts):
    p=urllib.parse.urlparse(url)
    return p.scheme in ("http","https") and p.netloc.lower() in hosts
def robots_ok(url):
    h=host(url)
    if h not in robots:
        rp=urllib.robotparser.RobotFileParser()
        rp.set_url(f"{urllib.parse.urlparse(url).scheme}://{h}/robots.txt")
        try: rp.read()
        except Exception: rp=None
        robots[h]=rp
    return True if robots[h] is None else robots[h].can_fetch(UA,url)
def fetch(url):
    h=host(url); wait=DELAY-(time.time()-last_hit.get(h,0))
    if wait>0:time.sleep(wait)
    last_hit[h]=time.time()
    req=Request(url,headers={"User-Agent":UA,"Accept":"text/html,application/xhtml+xml"})
    with urlopen(req,timeout=20) as res:
        if "html" not in res.headers.get("Content-Type","").lower():return None
        return res.read(2_000_000).decode(res.headers.get_content_charset() or "utf-8",errors="replace")
def clean(base,href):
    u=urllib.parse.urljoin(base,href.split("#")[0]); p=urllib.parse.urlparse(u)
    if p.scheme not in ("http","https") or p.path.lower().endswith((".pdf",".jpg",".jpeg",".png",".zip",".doc",".docx")):return None
    return urllib.parse.urlunparse((p.scheme,p.netloc,p.path,"",p.query,""))

def main():
    hosts=set()
    for seed in SEEDS:
        hosts.add(host(seed["url"]))
        queue.append((seed["url"],0,seed["country"],seed["conference"],seed["url"]))
    while queue and len(visited)<MAX_PAGES:
        url,depth,country,conference,root_url=queue.popleft()
        if url in visited or not allowed(url,hosts):continue
        visited.add(url)
        if not robots_ok(url):continue
        try:
            html=fetch(url)
            if not html:continue
            p=Parser();p.feed(html);title=" ".join(p.title)[:180]
            for href,label in p.links:
                target=clean(url,href)
                if not target:continue
                if host(target) not in hosts:
                    if depth==0 and KEYWORDS.search(label+" "+target):hosts.add(host(target))
                    else:continue
                if KEYWORDS.search(label+" "+target):
                    if SCHEDULE.search(label+" "+target):
                        candidates[target]={"country":country,"episcopal_conference":conference,"discovered_from":url,"candidate_url":target,"link_label":label[:180],"page_title":"","review_status":"NEEDS_HUMAN_REVIEW","event_status":"NOT_ESTABLISHED"}
                    if depth<MAX_DEPTH and target not in visited:
                        queue.append((target,depth+1,country,conference,root_url))
            if SCHEDULE.search(title+" "+url):
                candidates.setdefault(url,{"country":country,"episcopal_conference":conference,"discovered_from":root_url,"candidate_url":url,"link_label":"","page_title":title,"review_status":"NEEDS_HUMAN_REVIEW","event_status":"NOT_ESTABLISHED"})
        except (HTTPError,URLError,TimeoutError,ValueError):
            continue
    payload={"generated_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"pages_visited":len(visited),"candidate_count":len(candidates),"warning":"Discovery leads only. No record here is a verified parish, schedule or live event.","candidates":sorted(candidates.values(),key=lambda x:(x["country"],x["candidate_url"]))}
    OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n")
    print(f"Visited {len(visited)} pages; wrote {len(candidates)} review candidates.")
if __name__=="__main__":main()
