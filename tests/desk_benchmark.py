"""Offline desk benchmark. Uses an in-memory copy and synthetic article metadata."""
import json
import sqlite3
import statistics
import sys
import time
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from vox import newsroom as desk, relevance, store


def measure(db, count=3000):
    def bench(fn):
        times=[]
        for _ in range(7):
            start=time.perf_counter()
            fn()
            times.append(1000*(time.perf_counter()-start))
        return round(statistics.median(times),2)
    def size():
        return store.one(db,"PRAGMA page_count")*store.one(db,"PRAGMA page_size")
    base=size()
    start=time.perf_counter()
    idx=relevance.Index(db)
    titles=["Energy demand at a data center near the electric grid", "Developer productivity and software development",
            "Inventory changes in semiconductor manufacturing", "A measured rise in household inflation",
            "Training simulations on open models", "Changing trading routes in Southeast Asia"]
    test=[dict(title=titles[i%len(titles)]+" · "+str(i),url="https://example.org/record/"+str(i),
               byline="Synthetic",published="2025-03-01") for i in range(count)]
    results=[desk.discover(db,x,index=idx) for x in test]
    elapsed=time.perf_counter()-start
    assert all(r["result"]=="added" for r in results)
    after=size()
    start=time.perf_counter()
    repeats=sum(desk.discover(db,x,index=idx)["result"]=="unchanged" for x in test)
    duplicate_s=time.perf_counter()-start
    assert repeats==count
    assert size()==after
    return dict(rows=count,added_s=round(elapsed,3),bytes=after-base,repeats=repeats,repeat_s=round(duplicate_s,3),
       queue_ms=bench(lambda:desk.choose(db,dict(scope="queue",limit=12,offset=count//2))),
       relevance_ms=bench(lambda:desk.choose(db,dict(scope="leads",sort="relevance",limit=9))),
       related_ms=bench(lambda:desk.material(db,results[-1]["id"])),
       questions_ms=bench(lambda:desk.choose(db,dict(scope="questions",sort="relevance",limit=9))),
       summary_ms=bench(lambda:desk.summary(db)))


if __name__=="__main__":
    with TemporaryDirectory() as d,closing(sqlite3.connect(":memory:")) as db:
        store.initialize(Path(d))
        with closing(store.connect(Path(d))) as source:
            source.backup(db)
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        print(json.dumps(measure(db,int(sys.argv[1]) if len(sys.argv)>1 else 3000)))
