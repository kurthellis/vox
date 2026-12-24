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

VERSION = "pulse-words/2"
LINK = re.compile(r"(?:https?://|www\.)[\w.~:/?#@!$&'()*+,;=%-]+", re.I|re.ASCII)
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

# Function words for languages added in pulse-words/2. Earlier snapshots keep the tokens they were stored with.
FUNCTION = {k:frozenset(v.split()) for k,v in dict(
pt="""a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas para pra pro com sem sob sobre entre até ao aos à às
e ou mas porém nem que se como quando onde porque pois já não sim mais menos muito muita muitos muitas pouco também só apenas ainda sempre nunca
eu tu ele ela eles elas nós vós você vocês me te lhe lhes nos se si seu sua seus suas meu minha meus minhas nosso nossa nossos nossas este esta estes estas
esse essa esses essas isso isto aquele aquela aquilo qual quais quem cada todo toda todos todas outro outra outros outras mesmo mesma tão tanto
é são era foi ser sendo sido está estão estar estou tem têm ter tinha temos há haver vai vão ir pode podem poder deve devem faz fazer será seria seja sejam
assim então depois antes durante desde isso aqui ali lá bem etc aí num numa dessa desse dessas desses nessa nesse nesta neste desta deste""",
es="""a al algo ante antes aquel aquella así aun aún aunque bajo bien cada como cómo con contra cual cuales cuando de del desde donde dos durante e el él ella
ellas ellos en entre era eran es esa esas ese eso esos esta está están estar estas este esto estos fue fueron ha había hace hacer han has hasta hay he la las le les lo los
más me mi mis mismo misma mucho muchos muy ni no nos nosotros nuestra nuestro o otra otras otro otros para pero poco por porque puede pueden puesto que qué quien
se sea sean ser si sí sido sin sino sobre solo sólo son su sus tal también tan tanto te tener tiene tienen toda todas todo todos tu tus un una unas uno unos va van y ya yo""",
fr="""a à ai aie ainsi alors après as au aucun aucune aujourd'hui aura aurait aussi autre autres aux avait avant avec avez avoir avons ayant beaucoup bien car ce cela celle celles celui
cependant ces cet cette ceux chaque chez comme comment contre dans de des depuis donc dont du durant elle elles en encore entre es est et étaient était étant etc été être eu eux
fait faire faut font hors il ils je jusqu'à la là le les leur leurs lors lorsque lui ma mais même mêmes mes moi moins mon ne ni non nos notre nous on ont ou où par parce pas pendant peu peut peuvent
qu est-ce c'est n'est j'ai plus plusieurs plutôt pour pourquoi pourrait puis puisque quand que quel quelle quelles quels qu'il qu'ils qu'on qui quoi sa sans sauf se sera serait seront ses seulement si soient soit son sont sous sur ta
tel telle tels telles tous tout toute toutes très trop tu un une uns vers voir vont vos votre vous y sinon également doit doivent devrait devraient non plus ça cas""",
ko="""그 이 저 것 수 등 및 더 또 또한 그리고 그러나 하지만 그런데 그래서 있는 있습니다 있다 없는 없습니다 없다 하는 합니다 한다 했습니다 하고 해서 하여 하지 않는 않고
되는 됩니다 된다 되어 되고 위해 위한 대한 대해 때문에 때문 통해 경우 정말 너무 매우 많은 많이 모든 이런 그런 저런 이렇게 그렇게 어떤 우리 저는 제가 저의 저희 나는 내가
입니다 이다 아니라 아닌 같은 같습니다 지금 현재 다시 바랍니다 주세요 부탁드립니다 안녕하세요 안녕하십니까
것은 것이 것을 것도 것으로 것이다 것입니다 건 게 정도 이상 인한 받고 있고 있으며 아니고 없이 또는 혹은""").items()}
# Written Chinese and Japanese connectives missing from the first list. Used for new snapshots only.
FUNCTION["zh"]=frozenset("""或者 而且 因此 因為 因为 所以 如果 可以 應該 应该 需要 目前 以上 以下 其他 已經 已经 沒有 没有 還 还 都 會 会 能 要 把 使 及 且 若 則 则 該 该
此 每 各 做 很 更 最 只 才 又 再 向 至 由於 由于 但是 可能 進行 进行 相關 相关 提供 時 时 後 后 前 內 内 外 多 大 來 来 去 者 等等 如 如何 為何 什麼 什么 請 请 您 我們 我们 他们 應 可 並 元 萬 億 三 四 五 六 七 八 九 十 第 本 跟 著 性 高 起 看 種 名 次 項 點 於 即 若 仍 僅 既 尤其 甚至 例如 包括 以及 並且 然而 雖然 只是 就是 不是 還有 或是 各位 其實 非常 真的 這樣 這個 一個 一些 許多 很多 不要 不會 不能 希望 謝謝 您好""".split())
FUNCTION["en"]=frozenset("""many who being both having able due during after before up least almost plus either still while since also although however therefore whether upon per within without
because may might must shall need needs well us due etc even every much more most some such than then there these those through under until very what when where which why will would could should""".split())
FUNCTION["ja"]=frozenset("""よう ため もの ところ とき これ それ あれ ここ そこ そう どう また ので から まで など ただ けど けれど です ます でし まし ませ ん ない なく なっ なり
う よ ね か ば へ や り たい という といった において における によって により 思い 思う 思っ 言っ 言う いう ござい いただき ください 今 方 的 中 後 前 等 その他 あり いっ くる き 私 って い た した しました おり おる では ご ざ い まし まして けれども ま わけ そういう こういう あるいは く てい とか ら たち ふう やはり っ ん ない なく なっ なる ある あり あっ いる いっ し する すれ さ せ せる れ れる られ そして しかし つまり 一 二 三 四 五 六 七 八 九 十 点 等 的 者 さん くる き だっ でき できる ほど だけ くらい なん とおり つい ついて おい また まあ こと いう 私 私たち 我々 皆様 申し上げ""".split())
# Case and topic particles, longest first. A form is split only where the remaining stem also stands
# alone in the same snapshot, so a noun that merely ends in the same syllable stays whole.
JOSA = ("으로부터","에서부터","이라는","이라고","에게서","으로써","으로서","이라도","에서는","에서도","까지도","입니다","이라면","처럼","에서","에게","한테","까지","부터","으로","이나","이며","이고","라는","라고","보다","마다","조차","밖에","만큼","들의","들이","들은","들을","들에","은","는","이","가","을","를","에","의","와","과","도","만","로")


def stem(term,attested):
    for ending in JOSA:
        if term.endswith(ending) and len(term)-len(ending)>=2:
            root=term[:-len(ending)]
            if root in attested:
                return root
    return term


def attest(texts):
    """Korean forms that occur without a particle somewhere in the same texts."""
    return {normal(w) for t in texts for w in WORD.findall(t)}


def normal(s):
    return unicodedata.normalize("NFKC", s).casefold().replace("’","'")


ELIDED = re.compile(r"(?:[cdjlmnst]|qu|jusqu|lorsqu|puisqu)['’](?=\w)", re.I)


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


def tokenize(text,lang,phrases=(),attested=frozenset()):
    """Offsets are zero-based Python code points, end exclusive. Keep surface spans intact."""
    stops=STOP|FUNCTION.get(lang,frozenset())
    if lang in ("pt","es","fr","ko"):
        stops=FUNCTION[lang]
    parts=[]
    special=set(SPECIAL)|set(phrases)
    overlay=re.compile("|".join(re.escape(s) for s in sorted(special,key=lambda s:(-len(s),s))))
    # A web address is not something a writer said. Blanking it keeps every offset.
    text=LINK.sub(lambda m:"."*len(m[0]),text)
    for m in WORD.finditer(text):
        w=m[0]
        if lang=="fr" and (cut:=ELIDED.match(w)):   # l'État is État. The article stays in the text and out of the word.
            if len(w)>cut.end() and normal(w)!="aujourd'hui":
                parts.append((m.start(),m.start()+cut.end()-1))
                parts.append((m.start()+cut.end(),m.end()))
                continue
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
        if attested:
            term=stem(term,attested)
        if term=="996" or (term not in stops and not term.isdigit() and
                (len(term)>1 or CJK.search(term)) and len(term)<=60):
            tokens.append((term,a,b,"word"))
            if i:
                j,k=parts[i-1]
                prev=normal(text[j:k])
                if prev not in stops and len(prev)>1 and not prev.isnumeric() and len(prev)<36 and (
                        text[k:a].isspace() or k==a and lang in ("zh","ja","yue")):
                    tokens.append((normal(text[j:b]),j,b,"phrase"))
    # User-specified idioms may include stop words or span normal word boundaries.
    for p in phrases:
        pattern=re.escape(p) if CJK.search(p) else r"(?<!\w)"+re.escape(p)+r"(?!\w)"
        for match in re.finditer(pattern,text,re.I):
            if not any(a==match.start() and b==match.end() for _,a,b,_ in tokens):
                tokens.append((normal(match[0]),match.start(),match.end(),"word" if CJK.search(p) else "phrase"))
    return sorted(set(tokens),key=lambda t:(t[1],t[2],t[0]))


def thin(docs):
    """Drop two-word phrases used in one passage only. In unspaced scripts nearly every adjacent pair is one."""
    use=Counter(k for d in docs for k in {(d[0],t) for t,_,_,u in d[1] if u=="phrase"})
    return [[x for x in tokens if x[3]!="phrase" or use[lang,x[0]]>1] for lang,tokens in docs]


def length(text,lang,phrases=()):
    """Running words, function words included. For unspaced scripts this counts dictionary segments."""
    if lang not in ("zh","ja","yue"):
        return sum(1 for _ in WORD.finditer(text))
    n=0
    for m in WORD.finditer(text):
        n+=sum(1 for _ in breaks(m[0],lang,SPECIAL)) if CJK.search(m[0]) else 1
    return n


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
