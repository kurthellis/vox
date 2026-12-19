"""Small deterministic synthetic corpus. Run python -m tests.load."""
from contextlib import closing
import ctypes
import json
from pathlib import Path
import statistics
import sys
import tempfile
import time

from vox.intake import ingest
from vox.query import query,analyze
from vox.store import initialize,connect,one


def memory():
    if sys.platform != "win32":
        return None
    values=(ctypes.c_size_t*10)()
    if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(values),ctypes.sizeof(values)):
        return values[1]


def bench():
    cpu=time.process_time()
    with tempfile.TemporaryDirectory() as temp:
        home=Path(temp)
        initialize(home,False)
        with closing(connect(home)) as db:
            start=time.perf_counter()
            with db:
                for i in range(100):
                    p={"source":{"title":f"Synthetic {i}","published":f"2000-01-{1+i%28:02d}"},
                       "passages":[],"statements":[]}
                    for j in range(50):
                        p["passages"].append(dict(text=f"Synthetic example {i} line {j} sector{j:02d}. More public health funding.",speaker=f"Test {i}",speaker_id=f"test{i}"))
                        p["statements"].append(dict(passage=j+1,tags=["Science","Public funding","Health care"],observations=[
                            dict(issue="care",version=1,score=1,status="expressed",rationale="Synthetic test only.")]))
                    ingest(db,p)
            seconds=time.perf_counter()-start
            metrics={}
            for name,filters in [("search",dict(q="sector17")),("combined",dict(q="sector12",tag="Science",issue="care")),("overview",dict(limit=1500))]:
                durations=[]
                for _ in range(9):
                    t=time.perf_counter()
                    result=query(db,filters)
                    stats=analyze(result["items"])
                    durations.append(1000*(time.perf_counter()-t))
                metrics[name]={"hits":result["total"],"median_ms":round(statistics.median(durations),2),"max_ms":round(max(durations),2)}
                assert stats["coverage"]["n"]==(1500 if name=="overview" else 100)
            print(json.dumps(dict(synthetic=True,statements=5000,sources=100,index_seconds=round(seconds,3),
                             queries=metrics,cpu_seconds=round(time.process_time()-cpu,3),peak_working_set=memory(),
                             db_bytes=one(db,"pragma page_size")*one(db,"pragma page_count"))))


if __name__=="__main__":
    bench()
