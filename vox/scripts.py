"""Offline reading suggestions. Never overwrite context with a spelling guess."""
import json
import unicodedata
from .lexical import normal
from .store import one

PLACES = {
    ("ja","東京"):("とうきょう","Tokyo"), ("ja","日本"):("にほん / にっぽん","Japan"),
    ("zh","香港"):("Xiānggǎng","Hong Kong"), ("yue","香港"):("hoeng1 gong2","Hong Kong"),
    ("zh","北京"):("Běijīng","Beijing"), ("zh","新加坡"):("Xīnjiāpō","Singapore"),
    ("ko","서울"):("Seoul","Seoul"), ("ar","القاهرة"):("al-Qāhira","Cairo"),
    ("he","ירושלים"):("Yerushalayim","Jerusalem"), ("ru","Москва"):("Moskva","Moscow"),
}
TABLES = {
    "ru":("абвгдеёжзийклмнопрстуфхцчшщъыьэюя","a b v g d e yo zh z i y k l m n o p r s t u f kh ts ch sh shch ʺ y ʹ e yu ya"),
    "ar":("ءابتثجحخدذرزسشصضطظعغفقكلمنهويىةأإؤئآ","ʾ ā b t th j ḥ kh d dh r z s sh ṣ ḍ ṭ ẓ ʿ gh f q k l m n h w y ā h ʾ ʾ ʾ ʾ ʾā"),
    "he":("אבגדהוזחטיךכלםמןנסעףפץצקרשת","ʾ b g d h w z ḥ ṭ y k k l m m n n s ʿ p p ts ts q r sh t"),
}
KANA = dict(zip("あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ",
    "a i u e o ka ki ku ke ko sa shi su se so ta chi tsu te to na ni nu ne no ha hi fu he ho ma mi mu me mo ya yu yo ra ri ru re ro wa wo n ga gi gu ge go za ji zu ze zo da ji zu de do ba bi bu be bo pa pi pu pe po".split(),strict=True))


def romaji(kana):
    result=[]
    double=False
    for ch in kana:
        if "ァ"<=ch<="ヶ":
            ch=chr(ord(ch)-96)
        if ch=="っ":
            double=True
            continue
        if ch in "ゃゅょ" and result and result[-1].endswith("i"):
            base=result.pop()[:-1]
            result.append(base+("" if base in ("sh","ch","j") else "y")+"auo"["ゃゅょ".index(ch)])
            continue
        if ch=="ー" and result:
            result.append(result[-1][-1])
            continue
        if ch not in KANA and ch not in " /":
            return ""
        syllable=KANA.get(ch,ch)
        result.append((syllable[0] if double else "")+syllable)
        double=False
    return "".join(result) if not double else ""


def hangul(ch):
    n=ord(ch)-0xac00
    if not 0<=n<11172:
        return ch
    start="g,kk,n,d,tt,r,m,b,pp,s,ss,,j,jj,ch,k,t,p,h".split(",")
    vowel="a ae ya yae eo e yeo ye o wa wae oe yo u wo we wi yu eu ui i".split()
    end=",k,k,k,n,n,n,t,l,k,m,l,l,l,p,l,m,p,p,t,t,ng,t,t,k,t,p,t".split(",")
    return start[n//588]+vowel[n//28%21]+end[n%28]


def suggest(db,lang,text):
    lang=lang.lower().split("-")[0]
    entry=json.loads(one(db,"SELECT entry FROM pulse_gloss WHERE lang=? AND term=?",lang,normal(text)) or "{}")
    value,english=PLACES.get((lang,text),("",""))
    method={"zh":"Pinyin","yue":"Jyutping","ja":"Kana","ko":"Revised Romanization"}.get(lang,"Editorial transliteration")
    if entry.get("reading"):
        value=entry["reading"]
        method=entry.get("resource",method)
    elif not value and lang=="ja" and romaji(text):
        value=text
    elif not value and lang in TABLES:
        letters,latin=TABLES[lang]
        table=dict(zip(letters,latin.split(),strict=True))
        if any(ch in table for ch in text.lower()):
            value="".join(table.get(ch,ch) for ch in text.lower() if not unicodedata.combining(ch))
            method="Letter mapping · no vowel restoration or contextual rules"
    elif not value and lang=="ko" and any("가"<=ch<="힣" for ch in text):
        value="".join(map(hangul,text))
        method="Hangul syllables · no sound changes"
    return dict(candidates=value,english=entry.get("english") or english,method=method if value else "",
                romaji=romaji(value) if lang=="ja" else "",certainty="Candidate only · verify in context",
                note=" · ".join(filter(None,[entry.get("ref"),entry.get("license")])))


def translation_route(lang, difficult=False, consequential=False):
    code=lang.lower().split("-")[0]
    return "Sol" if consequential or code=="yue" or (code=="yo" and difficult) else "Luna"
