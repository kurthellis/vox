"""Run python -m vox --help."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sys

from . import intake, media, query, service, server
from .store import HOME, initialize, connect, restore, dump


def main():
    p = argparse.ArgumentParser(description="Vox research workspace")
    p.add_argument("--home", type=Path, default=HOME)
    sub = p.add_subparsers(dest="command",required=True)
    web = sub.add_parser("serve")
    web.add_argument("--port", type=int, default=8953)
    web.add_argument("--open", action="store_true")
    for action in ["preview","import","correct","issue","tag","study","statement","link","feed","refresh","map","dimension"]:
        cmd = sub.add_parser(action)
        cmd.add_argument("file",help="UTF-8 package, or - for stdin")
        cmd.add_argument("--title")
        cmd.add_argument("--study")
    cmd=sub.add_parser("toolbot")
    cmd.add_argument("tool",nargs="?",default="help")
    cmd.add_argument("input",nargs="?",default="{}")
    for action in ["search","export"]:
        cmd = sub.add_parser(action)
        cmd.add_argument("q",nargs="?",default="")
        for field in ["study","category","source","tag","issue","version","kind","status","review","after","before","limit","offset","person","map","stance","role","assessment","minor","id"]:
            cmd.add_argument("--"+field)
        if action == "export":
            cmd.add_argument("--format",choices=["csv","json","summary","pairs","map"],default="json")
            cmd.add_argument("--out",type=Path,required=True)
    sub.add_parser("restore").add_argument("file")
    sub.add_parser("inspect").add_argument("id")
    for name in ["workspace","backup","cache-media"]:
        sub.add_parser(name)
    args = vars(p.parse_args())
    action, home = args.pop("command"),args.pop("home").expanduser().resolve()
    if action == "restore":
        home.mkdir(parents=True,exist_ok=True)
        return restore(home,args["file"])
    if action=="cache-media":
        return media.cache(home)
    initialize(home)
    if action=="serve":
        return server.serve(home,args["port"],args["open"])
    with closing(connect(home)) as db, db:
        if action=="toolbot":
            if args["tool"]=="help":
                return service.read(db,"toolbot",{},home)
            raw=args["input"]
            text=sys.stdin.read() if raw=="-" else Path(raw[1:]).read_text(encoding="utf-8-sig") if raw.startswith("@") else raw
            return service.write(db,"toolbot",dict(tool=args["tool"],input=json.loads(text)),home)
        if action=="export":
            out, fmt = args.pop("out"),args.pop("format")
            with out.open("xb") as f:
                f.write(query.export(db,args,fmt))
            return {"saved":str(out)}
        if action in ["search","workspace","inspect"]:
            return service.read(db, "statement" if action=="inspect" else action, args, home)
        if "file" in args:
            path = Path(args["file"])
            text = sys.stdin.read() if str(path)=="-" else path.read_text(encoding="utf-8-sig")
            if path.suffix.lower() in [".vtt",".srt",".txt",".md"]:
                data = dict(source={"title":args["title"] or path.stem},transcript=text,format=path.suffix[1:])
            else:
                data = intake.load(text)
            if args.get("study"):
                data["studies"]=[args["study"]]
        else:
            data = {}
        return service.write(db,action,data,home)


if __name__ == "__main__":
    try:
        result = main()
        if result is not None:
            sys.stdout.buffer.write((dump(result)+"\n").encode())
    except KeyboardInterrupt:
        pass
    except Exception as e:
        sys.exit("Vox — "+str(e))
