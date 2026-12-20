"""Original-script spans, reproducible sampling and document-level contrasts."""
from collections import Counter, defaultdict
import ctypes
import hashlib
from itertools import zip_longest
import math
import re
import sys
import unicodedata

from .store import check

VERSION = "pulse-words/1"
WORD = re.compile(r"[#＃][\w\u0300-\u036f]+|[\w\u0300-\u036f]+(?:[-'’][\w\u0300-\u036f]+)*", re.UNICODE)
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]")
SPECIAL = ("996.ICU", "996", "躺平", "摆烂", "擺爛", "内卷", "內卷", "內捲", "內捲化",
           "非典型", "新型コロナウイルス", "感染症", "公共交通", "人工知能", "緊急事態宣言",
           "香港人", "唔係", "打工仔", "工作制", "上班族")
STOP = set("""mention a an the of in on are is be for was were not it he she they them its or from to with by and
you i we us our your at as just has have if so but out do does will would may could can should this that
which there these those any about more my most been what no their me some also than other when how like
then one very much why into only an here all had when did because you're it's i'm don't that's i'll get
can’t can't going thing really such way see something got might use make think people even well much say know
的 了 是 在 和 有 也 而 与 與 为 為 中 於 于 被 对 對 人 这 這 一 就 等 将 將 以及 或 从 從 上 下 我 你 他 她
年 月 日 说 說 记者 一个 一個 自己 但 所 示 到 并 其 以 之 让 讓 成 不 由 等等 地 这种 這種 他們 他们
は の に を から が で と も ある いる こと です ます て し た する れ さ この その や な だ して として について""".split())


def normal(s):
    return unicodedata.normalize("NFKC", s).casefold().replace("’","'")


def ident(language, text, kind="word"):
    return kind + "-" + hashlib.sha256((language+"\n"+normal(text)).encode()).hexdigest()[:20]


def load_icu():
    """Use the system dictionary breaker. ICU offsets are UTF-16 units."""
    if sys.platform != "win32":
        return None
    try:
        dll=ctypes.CDLL("icu.dll")
        ptr=ctypes.c_void_p
        dll.ubrk_open.argtypes=[ctypes.c_int,ctypes.c_char_p,ptr,ctypes.c_int,ctypes.POINTER(ctypes.c_int)]
        dll.ubrk_open.restype=ptr
        dll.ubrk_next.argtypes=[ptr]
        dll.ubrk_close.argtypes=[ptr]
        return dll
    except (OSError,AttributeError):
        return None


ICU=load_icu()
ENGINE=VERSION+("/windows-icu" if ICU else "/portable")


def breaks(raw,lang,vocabulary):
    if ICU:
        buf=raw.encode("utf-16-le")
        units={0:0}
        n=0
        for i,ch in enumerate(raw,1):
            n+=1+(ord(ch)>65535)
            units[n]=i
        status=ctypes.c_int(0)
        ptr=ICU.ubrk_open(1,lang.encode("ascii"),buf,n,ctypes.byref(status))
        if ptr:
            try:
                first=0
                while (end:=ICU.ubrk_next(ptr))!=-1:
                    yield units[first],units[end]
                    first=end
                return
            finally:
                ICU.ubrk_close(ptr)
    # Conservative fallback for other desktops. Prefer known phrases over single Han.
    start=0
    while start<len(raw):
        for length in range(min(24,len(raw)-start),0,-1):
            if raw[start:start+length] in vocabulary:
                break
        if length==1:
            run=re.match(r"[ァ-ヴー]+|[ぁ-ん]+|[a-zA-Z0-9]+",raw[start:])
            if run:
                length=len(run.group())
        yield start,start+length
        start+=length


def tokenize(text,lang,phrases=()):
    """Offsets are zero-based Python code points, end exclusive. Keep surface spans intact."""
    parts=[]
    special=set(SPECIAL)|set(phrases)
    overlay=re.compile("|".join(re.escape(s) for s in sorted(special,key=lambda s:(-len(s),s))))
    for m in WORD.finditer(text):
        w=m[0]
        if w[0] in "#＃" or lang not in ("zh","ja","yue") or not CJK.search(w):
            parts.append((m.start(),m.end()))
            continue
        start=0
        for item in [*overlay.finditer(w),None]:
            end=item.start() if item else len(w)
            if end>start:
                for a,b in breaks(w[start:end],lang,special):
                    parts.append((m.start()+start+a,m.start()+start+b))
            if item:
                parts.append((m.start()+item.start(),m.start()+item.end()))
                start=item.end()
    tokens=[]
    for i,(a,b) in enumerate(parts):
        term=normal(text[a:b])
        if term=="996" or (term not in STOP and not term.isdigit() and
                (len(term)>1 or CJK.search(term)) and len(term)<=60):
            tokens.append((term,a,b,"word"))
            if i:
                j,k=parts[i-1]
                prev=normal(text[j:k])
                if prev not in STOP and len(prev)>1 and not prev.isnumeric() and len(prev)<36 and (
                        text[k:a].isspace() or k==a and lang in ("zh","ja","yue")):
                    tokens.append((normal(text[j:b]),j,b,"phrase"))
    # User-specified idioms may include stop words or span normal word boundaries.
    for p in phrases:
        pattern=re.escape(p) if CJK.search(p) else r"(?<!\w)"+re.escape(p)+r"(?!\w)"
        for match in re.finditer(pattern,text,re.I):
            if not any(a==match.start() and b==match.end() for _,a,b,_ in tokens):
                tokens.append((normal(match[0]),match.start(),match.end(),"word" if CJK.search(p) else "phrase"))
    return sorted(set(tokens),key=lambda t:(t[1],t[2],t[0]))


def signature(text):
    return " ".join(normal(t) for t in WORD.findall(text))


def draw(frame,order,limit,dedupe=True):
    """Rank by the recorded score, never silently replace unsupported ranking."""
    check(order in ("time","top","threads"),"Choose chronological, top or across threads")
    docs=sorted(frame,key=lambda d:(d["published"],d["id"]))
    if order=="top":
        check(all(isinstance(d["score"],int) for d in docs),"This source has no complete comment scores")
        docs.sort(key=lambda d:-d["score"])
    if order=="threads":
        lanes=defaultdict(list)
        for d in docs:
            lanes[d["thread"]].append(d)
        docs=[d for group in zip_longest(*lanes.values()) for d in group if d]
    chosen=[]
    seen=set()
    skipped=0
    for d in docs:
        key=signature(d["body"])
        if dedupe and key in seen:
            skipped+=1
            continue
        seen.add(key)
        chosen.append(d)
        if limit and len(chosen)>=limit:
            break
    return chosen,skipped


def log_odds(a,n,b,m,strength=12):
    """Empirical Beta prior for presence vs absence, distinct from multinomial token odds."""
    p=(a+b+.5)/(n+m+1)
    x,y=strength*p,strength*(1-p)
    cells=(a+x,n-a+y,b+x,m-b+y)
    delta=math.log(cells[0]/cells[1])-math.log(cells[2]/cells[3])
    se=math.sqrt(sum(1/z for z in cells))
    return delta/se,delta,se


def count(docs,kind="all"):
    frequency,df,attention=Counter(),Counter(),Counter()
    examples={}
    threads=defaultdict(set)
    quoted=Counter()
    repetitive=0
    stance=Counter()
    targets=defaultdict(Counter)
    examples_by_quote={}
    for d in docs:
        found=set()
        for term,start,end,unit in d["tokens"]:
            if kind not in ("all",unit):
                continue
            key=d["lang"],term,unit
            frequency[key]+=1
            examples.setdefault(key,d["body"][start:end])
            found.add(key)
        df.update(found)
        for k in found:
            threads[k].add(d["thread"])
            attention[k]+=max(0,d["score"] or 0)
        # One vote per document per repeated 9-word sequence, including copied quotes.
        words=([t for t,_,_,u in d["tokens"] if u=="word"] if d["lang"] in ("zh","ja","yue")
               else signature(d["body"]).split())
        for phrase in {tuple(words[i:i+9]) for i in range(len(words)-8)}:
            quoted[phrase]+=1
            if quoted[phrase]==1:
                examples_by_quote[phrase]=[d["id"]]
            elif quoted[phrase]==2:
                examples_by_quote[phrase].append(d["id"])
        repetitive+=int(len(words)>=18 and len(set(words))/len(words)<.48)
        status=d["meta"].get("stance","unreviewed")
        stance[status]+=1
        if d["meta"].get("stanceTarget"):
            targets[d["meta"]["stanceTarget"]][status]+=1
    echoes=sorted({tuple(ids) for ids in examples_by_quote.values() if len(ids)>1})[:6]
    return dict(df=df,frequency=frequency,attention=attention,examples=examples,threads=threads,
                repeated=sum(v>1 for v in quoted.values()),repetitive=repetitive,stance=dict(stance),targets=dict(targets),echoes=echoes)
