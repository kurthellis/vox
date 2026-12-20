"""Optional local operator. Run under Econoland's Python. No arbitrary code in a plan."""
import argparse
import contextlib
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import sys
import time

METHODS = {"query", "association", "ols", "distribution", "offsets", "rolling_r", "window"}
VERSION = "vox-econoland/1"
LIMIT = 1500000


def check(ok, message):
    if not ok:
        raise ValueError(message)


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",",":")).encode()


def sha(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def spec_for(test):
    check(test["method"] in METHODS, "Select a supported local instrument")
    items=test["items"]
    check(isinstance(items,list) and isinstance(test.get("params",{}),dict),"Check instrument inputs")
    check(1<=len(items)<=6 and all(isinstance(v,str) and 0<len(v)<=200 for v in items),"Check series identifiers")
    return dict(schema="econoland.widget/3",method=test["method"],items=items,
                display=test["display"],params=test.get("params",{}),
                **{"from":test.get("from",""),"to":test.get("to","")})


def summarize(test,raw):
    metrics=[]
    def add(label,value,unit="",interval=None):
        if isinstance(value,(float,int)) and math.isfinite(value):
            m=dict(label=label[:200],value=value,unit=unit[:120])
            if interval and None not in interval:
                m["interval"]=interval
            metrics.append(m)
    n=raw.get("sample",{}).get("n")
    names=raw.get("names",test["items"])
    units=raw.get("input_units",raw.get("units",[]))
    if "matrix" in raw:
        for i,row in enumerate(raw["matrix"]):
            for j in range(i+1,len(row)):
                add(names[i]+" × "+names[j],row[j],"ρ" if raw.get("metric")=="spearman" else "r")
    elif "model" in raw:
        for i,c in enumerate(raw["model"]["coefficients"]):
            add("Intercept" if not i else names[i-1],c["estimate"],"coefficient",c.get("ci"))
        add("R squared",raw["model"].get("r2"))
    elif raw.get("shape")=="section":
        for j,v in enumerate(raw["values"]):
            add(names[j],v,units[j])
        n="snapshot"
    elif test["method"]=="distribution":
        for name,g in zip(names,raw["groups"]):
            for k in ("median","mean","sd"):
                add(name+" · "+k,g.get(k),raw.get("unit",""))
    elif test["method"]=="offsets":
        for p in raw.get("profile",[]):
            if isinstance(p,dict):
                add("Lag "+str(p.get("k",p.get("lag")))+" · n="+str(p.get("n")),p.get("r"),"r")
    else:
        counts=[]
        for i,line in enumerate(raw.get("series",[])):
            pairs=[(k,v) for k,v in line if v is not None]
            if not pairs:
                continue
            counts.append(len(pairs))
            for k,v in ([pairs[0],pairs[-1]] if len(pairs)>1 else pairs):
                add(names[i]+" · "+str(k),v,units[i] if i<len(units) else raw.get("unit",""))
        if n is None:
            n=counts
    return dict(spec=test,digest=sha(raw),build=raw.get("build"),cutoff=raw.get("cutoff"),
        inputs=[{k:v[k] for k in ("dataset","retrieved_at","sha256","adapter_version") if k in v}
                for v in raw.get("inputs",[])[:12] if isinstance(v,dict)],
        instrument=raw.get("operation",test["method"]+"@1"),
        resolver=raw.get("resolver",raw.get("schema","econoland.widget/3")),n=n,metrics=metrics[:48],
        warnings=[str(x)[:1900] for x in raw.get("warnings",[])[:30] if x])


def publish_data(record,source,run):
    """Only for locally prepared, explicitly supplied numeric tables."""
    recipe=source["recipe"]
    key=recipe["id"]
    check(re.fullmatch("[a-z][a-z0-9]{2,36}",key),"Use a simple import ID")
    fields=[s["column"] for s in recipe["series"]]
    check(len(fields)<=40 and 0<len(source["rows"])<=10000,"Split this table")
    path=record.folder/"data"/(key+".csv")
    with path.open("x",encoding="utf8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["date",*fields])
        for row in source["rows"]:
            check(re.fullmatch(r"\d{4}-\d\d-\d\d",row["date"]),"Use calendar dates")
            values=[row.get(field) for field in fields]
            check(all(x is None or (type(x) in (int,float) and math.isfinite(x)) for x in values),
                  "Only finite numbers and gaps are supported")
            writer.writerow([row["date"],*values])
    record.publish_series(recipe,path,run=run)
    record.add_dataset(key,recipe["title"],recipe["description"],path,purpose=recipe["description"],
                       run=run,frequency=recipe["frequency"],published_as="import:"+key)
    return dict(name=recipe["title"],version=hashlib.sha256(path.read_bytes()).hexdigest(),
                series=["import:"+key+":"+s["id"] for s in recipe["series"]],source=recipe["source"],
                retrieval=source.get("retrieval",""),transformation=recipe["description"])


def run_plan(pack,home,materials=None):
    from econoland.investigations import record as inv
    from econoland.workspace.canvas import CanvasService
    from econoland.paths import layout
    from econoland.workspace import laboratory

    materials=materials or {}
    q=pack["question"]
    check(pack["schema"]=="vox-research/1" and sha(q)==pack["plan_hash"],"Invalid or changed plan")
    check(len(encoded(pack))<=LIMIT and 0<len(q["tests"])<=16,"Check plan size and instrument count")
    check([e["id"] for e in pack["evidence"]]==q["statements"],"Check originating statements")
    specs=[spec_for(t) for t in q["tests"]]
    ident="vox-"+pack["plan_hash"][:22]
    dest=inv.root(home)/ident
    cached=dest/"data"/"return.json"
    if cached.is_file():
        value=json.loads(cached.read_text(encoding="utf8"))
        check(value["plan_hash"]==pack["plan_hash"],"Unexpected cached plan")
        return value
    check(not dest.exists(),"Run already started. Check its history and save a new plan revision before retrying.")
    run_id="analysis-1"
    checks=[]
    # Preflight ordinary plans before creating persistent objects. Private input tables
    # must first go through the typed import contract in the Investigation.
    if not materials.get("tables"):
        service=CanvasService(layout(home))
        try:
            for spec in specs:
                service.resolve(spec,0)
        finally:
            service.close()
    title=q["title"][:112]
    desc=("Study of the evidence for the following Vox question. "+(q["description"] or title))[:1190]
    i=inv.create(home,ident,title,desc,q["title"],methodology=q["method"],
        hypotheses=[dict(id="H"+str(j+1),claim_type="descriptive",statement=h) for j,h in enumerate(q["hypotheses"])],
        tags=["Vox","Exploratory"])
    (i.folder/"data"/"plan.json").write_bytes(encoded(pack))
    shutil.copyfile(Path(__file__),i.folder/"code"/"laboratory.py")
    i.add_function("laboratory","Vox investigation operator","Execute the stated series selection using Econoland instruments.",
                   "code/laboratory.py")
    i.add_source("plan","Research question and source passages","The originating Vox revision and its evidence references.",
                 "data/plan.json",plan_hash=pack["plan_hash"])
    for j,e in enumerate(pack["evidence"]):
        i.add_source("reading-"+str(j+1),("Statement · "+e["headline"])[:118],"Source of the original claim behind this Vox investigation. "+e["title"][:950],
                     e["url"] or "vox:"+e["id"],statement=e["id"],fingerprint=e["fingerprint"])
    for j,d in enumerate(materials.get("references",[])):
        i.add_source("data-"+str(j+1),d["name"],"Evidence for comparison with the original Vox question. "+d["description"],d["source"],version=d["version"])
    tables=list(materials.get("references",[]))
    if materials:
        (i.folder/"data"/"inputs.json").write_bytes(encoded(materials))
    with i.run(run_id,"Exploratory comparison","Measurements returned by the saved Econoland Study specifications.",
               function="laboratory",config=dict(plan=pack["plan_hash"],tests=specs,materials=sha(materials))) as r:
        for source in materials.get("tables",[]):
            tables.append(publish_data(i,source,run_id))
        c=CanvasService(layout(home))
        try:
            for j,(test,spec) in enumerate(zip(q["tests"],specs)):
                t=time.perf_counter()
                raw=c.resolve(spec,0)[0]
                m=summarize(test,raw)
                m["elapsed_ms"]=round((time.perf_counter()-t)*1000,3)
                r.path("analysis-"+str(j+1)+".json").write_bytes(encoded(raw))
                checks.append(m)
            study=c.create(dict(title=title,subject="Vox",question=q["title"],
                           lineage={"investigation":ident,"run":run_id}))
            i.link_study(study["study_id"],title)
            for j,(test,spec) in enumerate(zip(q["tests"],specs)):
                explanation=test.get("description") or q["method"] or desc
                study=c.route("add",dict(study=study["study_id"],version=study["version"],origin="agent",
                    title=test["title"][:115],span=12 if test.get("wide") else 6,rows=9,
                    style=dict(color=["teal","blue","clay","indigo"][j%4],subtitle=explanation[:175]),
                    context=dict(interpretation=dict(text=explanation[:1700],author="agent")),spec=spec))
                checks[j]["recipe"]=study["placements"][-1]["recipe"]
            r.path("study.json").write_bytes(encoded(dict(study=study["study_id"],version=study["version"],analyses=checks)))
        finally:
            c.close()
    run=json.loads((i.folder/i.record["runs"][-1]["record"]).read_text(encoding="utf8"))
    if not tables:
        for sid in dict.fromkeys(item for spec in specs for item in spec["items"]):
            tables.append(dict(name=sid,series=[sid],version=sha(run["inputs"]),retrieval=run["started_at"]))
    finding=materials.get("finding") or "Exploratory measurements are available. Review the sample, units and comparison before interpreting them."
    limits=materials.get("limitations") or q["limitations"] or "Exploratory comparison. No causal identification."
    i.add_result("return","Evidence returned to the originating question",finding,kind="descriptive",
                 claim_type="descriptive",runs=[run_id],caveats=limits)
    i.set(limitations=[limits],next_steps=[q["next"]] if q["next"] else [])
    inv.render(i)
    problems=inv.validate(i.record,i.folder)
    check(not problems,str(problems))
    result=dict(schema="vox-result/1",research=q["id"],revision=q["revision"],plan_hash=pack["plan_hash"],
        investigation=ident,study=study["study_id"],study_version=study["version"],completed=run["finished_at"],
        run=run_id,run_hash=sha(run),code=run["code"],operator=VERSION,laboratory=laboratory.VERSION,
        datasets=tables,analyses=checks,level=materials.get("level","empirical observation"),
        finding=finding,limitations=limits,uncertainty=materials.get("uncertainty","See the per-test diagnostics."),
        scope=q["population"],duration=run["elapsed_s"])
    check(len(encoded(result))<=LIMIT,"Result too large")
    cached.write_bytes(encoded(result))
    return result


def main():
    p=argparse.ArgumentParser()
    target=p.add_mutually_exclusive_group(required=True)
    target.add_argument("--owner",action="store_true")
    target.add_argument("--home",type=Path)
    p.add_argument("--plan",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--search",action="store_true")
    args=p.parse_args()
    if args.owner:
        # This entry point runs with the installed checkout as its working directory.
        sys.path.insert(0,str(Path.cwd()/"src"))
    from econoland.paths import layout
    data=args.plan.read_bytes() if args.plan else sys.stdin.buffer.read(LIMIT+1)
    check(len(data)<=LIMIT,"Package too large")
    with contextlib.redirect_stdout(sys.stderr):
        workspace=layout("owner" if args.owner else args.home)
        if args.search:
            from econoland.workspace.canvas import CanvasService
            c=CanvasService(workspace)
            try:
                result=c.route("search",dict(q=json.loads(data)["q"]))
                payload=[{k:r.get(k) for k in ("series_id","title","unit","frequency","dataset_id",
                         "first_period_end","last_period_end","synthetic","description")}
                         for r in result["results"][:24]]
            finally:
                c.close()
        else:
            payload=run_plan(json.loads(data),workspace.home)
    if args.output:
        with args.output.open("xb") as f:
            f.write(encoded(payload))
    else:
        sys.stdout.buffer.write(encoded(payload))


if __name__=="__main__":
    main()
