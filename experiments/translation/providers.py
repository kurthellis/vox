"""Standard-library API transport. Never log URLs, headers or exception bodies."""
import concurrent.futures
import json
import os
import sys
import urllib.error
import urllib.request

GOOGLE = "https://translation.googleapis.com/language/translate/v2"
OPENAI = "https://api.openai.com/v1"
ANTHROPIC = "https://api.anthropic.com/v1"
ROUTER = "https://openrouter.ai/api/v1"
KEYS = {GOOGLE:"GOOGLE_CLOUD_API_KEY", OPENAI:"OPENAI_API_KEY",
        ANTHROPIC:"ANTHROPIC_API_KEY", ROUTER:"OPENROUTER_API_KEY"}


def key(name):
    if sys.platform=="win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,"Environment") as env:
                return winreg.QueryValueEx(env,name)[0].strip()
        except OSError:
            pass
    return os.environ.get(name,"").strip()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def request(base,path,body=None):
    headers={"User-Agent":"Vox-Language-Pilot/1","Content-Type":"application/json"}
    if body is not None or base!=ROUTER:
        secret=key(KEYS[base])
        if not secret:
            return "no-key",{}
        if base==GOOGLE:
            headers["X-Goog-Api-Key"]=secret
        elif base==ANTHROPIC:
            headers.update({"x-api-key":secret,"anthropic-version":"2023-06-01"})
        else:
            headers["Authorization"]="Bearer "+secret
    try:
        req=urllib.request.Request(base+path,None if body is None else json.dumps(body,ensure_ascii=False).encode(),headers)
        with urllib.request.build_opener(NoRedirect).open(req,timeout=50) as f:
            return str(f.status),json.load(f)
    except urllib.error.HTTPError as ex:
        return str(ex.code),{}
    except Exception as ex:
        return type(ex).__name__,{}


def inventory(base):
    path="/languages?target=en" if base==GOOGLE else "/models"+("?limit=100" if base==ANTHROPIC else "")
    status,data=request(base,path)
    rows=data.get("data",[])
    if base==GOOGLE:
        rows=sorted(x["language"] for x in data.get("data",{}).get("languages",[]))
    elif base==ROUTER:
        rows=[{"id":a["id"],"cost":{k:a["pricing"].get(k) for k in ["prompt","completion","request","internal_reasoning"]}}
              for a in rows if any(x in a["id"] for x in ("deepseek-v4","deepseek-v5","flash-lite","gpt-6","haiku-5","deepseek-flash"))]
    else:
        rows=[a["id"] for a in rows if any(s in a["id"] for s in ("gpt-6","haiku-5","haiku-4"))]
    return KEYS[base].split("_")[0],dict(status=status,models=rows)


if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        print(json.dumps(dict(pool.map(inventory,KEYS))))
