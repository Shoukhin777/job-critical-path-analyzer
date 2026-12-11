# Created and owned by Shoukhin.
"""Critical-path analysis for finite dependency graphs."""
import argparse
import heapq
import json

def analyze(jobs):
    if not isinstance(jobs,list) or len(jobs)>10000:
        raise ValueError("invalid job list")
    duration={};parents={}
    for j in jobs:
        if not isinstance(j,dict):
            raise ValueError("invalid job")
        i=j.get("id");d=j.get("duration");p=j.get("depends",[])
        if not isinstance(i,str) or not i.strip() or i in duration or type(d) is not int or not 0<=d<=10**12:
            raise ValueError("invalid job ID or duration")
        if not isinstance(p,list) or any(not isinstance(x,str) for x in p) or len(set(p))!=len(p):
            raise ValueError("invalid dependency list")
        duration[i]=d;parents[i]=sorted(p)
    children={i:[] for i in duration}
    indegree={}
    for i,p in parents.items():
        if i in p or not set(p)<=duration.keys():
            raise ValueError("unknown dependency or self-dependency")
        indegree[i]=len(p)
        for x in p:children[x].append(i)
    ready=[i for i,n in indegree.items() if n==0];heapq.heapify(ready)
    order=[];early={};finish={};pred={}
    while ready:
        i=heapq.heappop(ready);order.append(i)
        p=min(parents[i],key=lambda x:(-finish[x],x)) if parents[i] else None
        pred[i]=p;early[i]=finish[p] if p is not None else 0
        finish[i]=early[i]+duration[i]
        for x in children[i]:
            indegree[x]-=1
            if indegree[x]==0:heapq.heappush(ready,x)
    if len(order)!=len(duration):
        raise ValueError("dependency cycle")
    end=max(finish.values(),default=0);late={};late_finish={}
    for i in reversed(order):
        late_finish[i]=min((late[x] for x in children[i]),default=end)
        late[i]=late_finish[i]-duration[i]
    rows=[{"id":i,"duration":duration[i],"earliest_start":early[i],"earliest_finish":finish[i],
           "latest_start":late[i],"latest_finish":late_finish[i],"slack":late[i]-early[i],
           "critical":late[i]==early[i]} for i in sorted(duration)]
    path=[]
    # Choose an actual sink even when zero-duration successors exist.
    sinks=[i for i in order if not children[i]]
    i=min(sinks,key=lambda x:(-finish[x],x)) if sinks else None
    while i is not None:
        path.append(i);i=pred[i]
    return {"minimum_duration":end,"critical_path":path[::-1],"jobs":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:x=json.load(f)
        if not isinstance(x,dict):raise ValueError("object required")
        print(json.dumps(analyze(x.get("jobs")),indent=2))
    except (OSError,ValueError):p.error("invalid dependency inventory")
if __name__=="__main__":main()
