import sys, json
sys.path.insert(0,"scripts"); sys.argv=["x"]
import numpy as np, pandas as pd
exec(open("scripts/run_kdd_c4b.py").read().split("def work")[0])
from shiftlab.kdd.monitor import FullFeedback, run_monitor
facts=json.load(open("outputs/eia_forecast/facts.json"))
print("task | mean paired cost (stream) | mean cost late half | FF mix alarm | FF sr alarm")
for k,v in [("eia:"+k,v) for k,v in facts.items() if isinstance(v,dict)]:
    st=make("c4b",k,79_000_000,False); z=st.cost; n=len(z)
    a=run_monitor(st,FullFeedback(),0.1,engine="mix").alarm; b=run_monitor(st,FullFeedback(),0.1,engine="sr").alarm
    print(k,round(float(z.mean()),4),round(float(z[n//2:].mean()),4),a,b)
print("\nmax rolling-window mean paired cost (window 2000 events) and the event where it peaks")
for k,v in [("eia:"+k,v) for k,v in facts.items() if isinstance(v,dict)]:
    st=make("c4b",k,79_000_000,False); z=st.cost; w=2000
    cs=np.concatenate([[0],np.cumsum(z)]); r=(cs[w:]-cs[:-w])/w
    print(k,round(float(r.max()),3),int(r.argmax())+w//2, "frac windows >0.1:",round(float((r>0.1).mean()),3))
