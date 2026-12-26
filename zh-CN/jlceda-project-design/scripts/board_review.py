"""Offline candidate routing and evidence review. No EDA writes."""
import csv
import heapq
import json
import sys
from decimal import Decimal as D, DecimalException
from pathlib import Path

def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def need(ok, message="invalid data"):
    if not ok:
        raise ValueError(message)

def num(x, zero=False):
    need(type(x) is D and x.is_finite() and abs(x) <= D("1e15"))
    need((zero and x == 0) or x >= D("1e-15"))
    return x

def label(s):
    need(isinstance(s, str) and s and s.strip() == s)
    return s

def grade(delta):
    return "FAIL" if delta < 0 else "REVIEW" if not delta else "PASS"

def gaps(path):
    counts = dict(PASS=0, REVIEW=0, FAIL=0)
    targets = 0
    unknown = []
    worst = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        need(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames))
        aliases = dict(layer="层", net_a="网络A", net_b="网络B", object_a="图元A",
                       object_b="图元B", gap_mm="间距mm", base_mm="基准mm", target_mm="优化目标mm")
        fields = [aliases.get(k, k) for k in reader.fieldnames]
        need(len(set(fields)) == len(fields), "ambiguous CSV columns")
        for row in reader:
            row = {aliases.get(k, k): v for k, v in row.items()}
            need(None not in row and None not in row.values())
            layer = label(row["层"])
            def identity(side):
                name = row["网络"+side]
                if name.strip():
                    return ("net", label(name))
                return ("object", label(row["图元"+side]))
            a,b = identity("A"),identity("B")
            if "object" in (a[0],b[0]):
                unknown.append(reader.line_num)
            need(a != b)
            gap = D(row["间距mm"])
            base = num(D(row["基准mm"]))
            target = num(D(row["优化目标mm"]))
            need(gap.is_finite() and target >= base)
            margin = gap-base
            counts[grade(margin)] += 1
            targets += gap < target
            key = (layer,*sorted((a,b)))
            if key not in worst or margin < worst[key]["margin_mm"]:
                worst[key] = dict(line=reader.line_num, margin_mm=margin, row=row)
    need(worst, "empty CSV")
    return dict(rows=sum(counts.values()), counts=counts, below_target=targets,
                unknown_lines=unknown, groups=len(worst), worst=sorted(worst.values(),key=lambda x:x["margin_mm"])), bool(unknown or counts["FAIL"] or counts["REVIEW"])

def route(r):
    # Each node is a specific pad or waypoint on one layer.
    starts = r["starts"]
    end = label(r["end"])
    need(isinstance(starts,dict) and starts and end not in starts)
    penalty = num(r["via_cost_mm"],True)
    graph = {}
    rejected = 0
    need(isinstance(r["edges"], list) and r["edges"])
    for a,b,length,vias,clear,ret in r["edges"]:
        label(a)
        label(b)
        need(a!=b and type(clear) is bool and type(ret) is bool)
        num(length)
        need(num(vias,True)==int(vias))
        if not clear or not ret:
            rejected += 1
            continue
        for u,v in ((a,b),(b,a)):
            graph.setdefault(u,[]).append((v,length,vias))
    queue = [(num(cost,True),label(node),[node],D(0),D(0)) for node,cost in starts.items()]
    heapq.heapify(queue)
    seen = set()
    while queue:
        score,u,path,length,vias = heapq.heappop(queue)
        if u in seen:
            continue
        seen.add(u)
        if u == end:
            return dict(status="CANDIDATE",path=path,length_mm=length,vias=vias,
                        cost_mm=score,rejected_edges=rejected)
        for v,l,n in graph.get(u,[]):
            if v not in seen and v not in starts:
                heapq.heappush(queue,(score+l+n*penalty,v,path+[v],length+l,vias+n))
    return dict(status="NO_PATH",rejected_edges=rejected)

def review(r):
    kind = r["kind"]
    if kind == "route":
        return route(r)
    if kind == "copper":
        resistance = num(r["hot_mohm"])
        current = num(r["rms_a"])
        loss = current**2*resistance/1000
        out = dict(loss_w=loss, rms_mv=current*resistance,status="UNKNOWN")
        need(("theta_k_w" in r) == ("rise_limit_k" in r), "supply both thermal fields or neither")
        if "theta_k_w" in r:
            rise = loss*num(r["theta_k_w"])
            margin = num(r["rise_limit_k"])-rise
            out.update(rise_k=rise,margin_k=margin,status=grade(margin))
        return out
    if kind == "isolation":
        margins = {k:num(r[k+"_mm"],True)-num(r[k+"_required_mm"])
                   for k in ("air","creep")}
        return dict(margins_mm=margins,status=grade(min(margins.values())))
    if kind == "skew":
        delays = []
        for k in ("p","n"):
            need(isinstance(r[k],list) and r[k])
            delays.append(sum(num(l)*num(t) for l,t in r[k])+num(r[k+"_extra_ps"],True))
        skew = abs(delays[0]-delays[1])
        margin = num(r["limit_ps"])-skew
        return dict(delay_ps=delays,skew_ps=skew,margin_ps=margin,status=grade(margin))
    raise ValueError("unknown kind")

def run(path):
    if path.suffix.lower()==".csv":
        return gaps(path)
    rows = json.loads(path.read_text(encoding="utf-8-sig"),parse_float=D,parse_int=D,object_pairs_hook=unique)
    need(isinstance(rows,list) and rows)
    result = {}
    for r in rows:
        need(isinstance(r,dict))
        key = label(r["id"])
        need(key not in result,"duplicate id")
        result[key] = dict(source=label(r["source"]),kind=r["kind"],**review(r))
    return result, any(x["status"] not in ("PASS","CANDIDATE") for x in result.values())

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        need(len(sys.argv)==2,"provide JSON or CSV")
        data,flag = run(Path(sys.argv[1]))
        print(json.dumps(data,ensure_ascii=False,default=str,indent=2))
        sys.exit(int(flag))
    except (ValueError,KeyError,TypeError,DecimalException,OSError,csv.Error) as exc:
        print(json.dumps(dict(error=str(exc))))
        sys.exit(2)
