"""One explicit, bounded Stack Exchange API read. No background workers."""
from datetime import date, datetime, timedelta, timezone
from html import unescape
import json
import re
import threading
import time
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from .store import check, now
from .reading import digest

SITES=("academia","expatriates","money","travel","workplace")
gate=threading.Lock()
next_read=0


class Direct(HTTPRedirectHandler):
    def redirect_request(self,*args):
        raise ValueError("Unexpected API redirect")


def download(url):
    global next_read
    with gate:
        check(time.monotonic()>=next_read,"Wait for the API cooldown before trying again")
        next_read=time.monotonic()+2
        try:
            request=Request(url,headers={"User-Agent":"VoxResearch/1.7 (https://github.com/kurthellis/vox)"})
            with build_opener(Direct).open(request,timeout=15) as f:
                raw=json.loads(f.read(1_000_000))
        except (OSError,ValueError) as exc:
            next_read=time.monotonic()+60
            raise ValueError("API unavailable. No snapshot saved.") from exc
        next_read=time.monotonic()+max(2,int(raw.get("backoff",0)))
        check(raw.get("quota_remaining",0)>=20,"Low API quota. Stop collection.")
        return raw


def collect(args,fetch=download):
    site=args["site"]
    q=str(args["question"])
    check(args.get("reviewed") is True and site in SITES and re.fullmatch("[1-9][0-9]{0,9}",q),
          "Review permissions and select an eligible site and numeric question ID")
    start,end=map(date.fromisoformat,[args["start"],args["end"]])
    check(0<(end-start).days<=92 and end<=datetime.now(timezone.utc).date()+timedelta(days=1),
          "Use a historical window up to 92 days, end exclusive")
    seconds=lambda d:(d-date(1970,1,1)).days*86400
    url="https://api.stackexchange.com/2.3/posts/"+q+"/comments?"+urlencode(dict(
        site=site,fromdate=seconds(start),todate=seconds(end)-1,filter="withbody",
        pagesize=50,page=1,sort="creation",order="asc"))
    begin=time.perf_counter()
    raw=fetch(url)
    stamp=now()
    comments=[]
    for row in raw["items"][:50]:
        if row.get("content_license")!="CC BY-SA 4.0" or str(row["post_id"])!=q:
            continue
        author=row.get("owner",{})
        cid=str(row["comment_id"])
        body=unescape(re.sub("<[^>]*>"," ",row["body"]))
        body=re.sub(r'https?://\S+|\S*@\S+|(?:\d{1,3}\.){3}\d{1,3}|(?:[a-fA-F0-9]{0,4}:){4,}[a-fA-F0-9:]+','[mention]',body)
        if not body.strip():
            continue
        meta=dict(source=site,topic=site.title()+" · post "+q,rights="CC BY-SA 4.0",
                  url=f"https://{site}.stackexchange.com/questions/{q}#comment{cid}_{q}",
                  credit=unescape(author.get("display_name","Deleted contributor")),creditUrl=author.get("link",""),
                  license="https://creativecommons.org/licenses/by-sa/4.0/",fetched=stamp,
                  changes="Plain text with links, mentions and address patterns masked.")
        comments.append(dict(id=cid,body=body,thread=q,community=site,period="window",lang="en",
                        score=row["score"],published=datetime.fromtimestamp(row["creation_date"],timezone.utc).isoformat(),meta=meta))
    check(comments,"No matching licensed comments in that window")
    return dict(id="post-"+digest([url,stamp])[:16],title=site.title()+" · "+q,scope="One question · "+stamp[:10],
        prompt="Which concerns appear on this question?",fixture=False,top=True,groups={site:site.title()},
        periods={"window":dict(label=str(start)+" – "+str(end),start=str(start),end=str(end))},
        unit="comments",selection="First 50 question comments by creation, UTC. Scores observed at collection.",
        gaps="Answers, removed posts and unlicensed items excluded. Additional pages available: "+str(raw["has_more"]),
        requests=[dict(url=url,checked=stamp,returned=len(raw["items"]),seconds=round(time.perf_counter()-begin,3))],
        items=comments)
