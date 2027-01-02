"""Offline draft generator. All coordinates are integer grid cells, y increases down."""
import argparse
import json
import math
from heapq import heappush, heappop
from pathlib import Path


def need(test, message):
    if not test:
        raise ValueError(message)


def number(n, low=0):
    need(type(n) is int and low <= n <= 5000, "out of range grid integer")
    return n


def xy(v):
    need(len(v) == 2, "expected x,y")
    return tuple(number(i) for i in v)


def name(v):
    need(isinstance(v, str) and v.strip() == v and v, "empty identifier")
    return v


def rect(p, size, margin=0):
    x, y = p
    w, h = size
    return x-margin, y-margin, x+w-1+margin, y+h-1+margin


def cells(box):
    a,b,c,d = box
    return {(x,y) for x in range(a,c+1) for y in range(b,d+1)}


def simplify(path):
    out = []
    for p in path:
        if len(out)>1 and out[-2][0]==out[-1][0]==p[0]:
            out.pop()
        elif len(out)>1 and out[-2][1]==out[-1][1]==p[1]:
            out.pop()
        out.append(p)
    return out


def distance(a,b):
    return abs(a[0]-b[0])+abs(a[1]-b[1])


def trace(start, goals, blocked, valid):
    need(start not in blocked and valid(start), "blocked terminal")
    queue = [(0,0,start)]
    costs, prev = {start:0}, {}
    anchor = min(goals) if len(goals)==1 else None
    while queue:
        _,cost,p = heappop(queue)
        if cost != costs[p]:
            continue
        if p in goals:
            path = [p]
            while p != start:
                p = prev[p]
                path.append(p)
            return path[::-1]
        x,y = p
        for q in ((x+1,y),(x,y+1),(x-1,y),(x,y-1)):
            if valid(q) and q not in blocked and cost+1 < costs.get(q,math.inf):
                costs[q],prev[q] = cost+1,p
                heappush(queue,(cost+1+(distance(q,anchor) if anchor else 0),cost+1,q))
    raise ValueError("no route for this order and grid")


def draft(spec):
    mode = spec["mode"]
    W,H = xy(spec["grid"])
    need(0<W*H<=250000,"grid size")
    def inside(p):
        return 0<=p[0]<W and 0<=p[1]<H
    obstacles=set()
    for box in spec["blocks"]:
        a,b,c,d = map(number,box)
        need(a<=c<W and b<=d<H,"invalid obstacle")
        obstacles.update(cells(box))
    result={"status":"candidate","mode":mode}
    if mode in ("bga","pair"):
        return escape(spec,obstacles,inside,result)
    need(mode in ("schematic","place","route"),"unknown mode")
    gap=number(spec["gap"],1)
    terms, parts, pins, occupied = [],[],{},set()
    if mode!="route":
        refs=set()
        need(spec["parts"],"no parts")
        for item in spec["parts"]:
            ref=name(item["ref"])
            need(ref not in refs,"duplicate ref")
            refs.add(ref)
            size=xy(item["size"])
            w,h=size
            need(w*h and w<=W and h<=H,"bad envelope")
            anchor=xy(item["near"] if "at" not in item else item["at"])
            need(inside(anchor),"anchor outside grid")
            def fits(p):
                a,b,c,d=rect(p,size,gap)
                return inside((a,b)) and inside((c,d)) and not any(
                    a<=x<=c and b<=y<=d for x,y in obstacles|occupied)
            options=[anchor] if "at" in item else ((x,y) for y in range(H-h+1) for x in range(W-w+1))
            p=min((q for q in options if fits(q)),key=lambda q:distance(q,anchor),default=None)
            need(p is not None,"no placement for "+ref)
            parts.append(dict(ref=ref,at=p,size=size))
            occupied.update(cells(rect(p,size)))
            if mode=="schematic":
                need(item["pins"],"missing pins")
                for pin,entry in item["pins"].items():
                    dx,dy,net=entry
                    dx,dy=xy([dx,dy])
                    need(dx<w and dy<h and (dx in (0,w-1) or dy in (0,h-1)),"pin off perimeter")
                    pos=p[0]+dx,p[1]+dy
                    need(pos not in pins,"stacked terminals")
                    pins[pos]=name(net)
                    terms.append(dict(id=ref+"."+name(pin),net=net,at=pos))
        result["parts"]=parts
        if mode=="place":
            return result
    else:
        for net,points in spec["nets"].items():
            need(len(points)>=2,"missing endpoints")
            for q in points:
                p=xy(q)
                need(inside(p) and p not in obstacles and p not in pins,"bad terminal")
                pins[p]=name(net)
    need(pins,"no terminals")
    wires=[]
    def halo(points):
        return {(x+i,y+j) for x,y in points for i in range(1-gap,gap) for j in range(1-gap,gap)}
    need(gap<=16 and len(pins)<=500,"reduce module size")
    for net in dict.fromkeys(pins.values()):
        group=[p for p,v in pins.items() if v==net]
        need(len(group)>=2,"single terminal "+net)
        blocked=obstacles | (occupied-set(group)) | halo([p for p,v in pins.items() if v!=net])
        tree={group[0]}
        need(not blocked.intersection(group),"net clearance "+net)
        for p in group[1:]:
            if p in tree:
                continue
            path=trace(p,tree,blocked,inside)
            tree.update(path)
            wires.append(dict(id="W"+str(len(wires)+1),net=net,points=simplify(path)))
        obstacles.update(halo(tree))
    result["wires"]=wires
    if terms:
        from check_wires import analyze
        from decimal import Decimal
        result["terminals"]=terms
        audit=analyze(json.loads(json.dumps(result),parse_int=Decimal))
        need(audit["geometry_ok"] and not audit["separate_groups_by_net"],str(audit))
        result["preflight"]=audit
    return result


def escape(s,blocked,inside,out):
    # Chebyshev envelopes intentionally overestimate round features.
    def draw(points,r):
        region=set()
        for x,y in points:
            box=rect((x,y),(1,1),r)
            need(inside(box[:2]) and inside(box[2:]),"edge clearance")
            region.update(cells(box))
        need(not region.intersection(blocked),"obstacle or clearance conflict")
        return region
    if s["mode"]=="pair":
        pitch=number(s["pitch"],1)
        radius=number(s["radius"],1)
        need(pitch>2*radius and radius<=16,"pair spacing")
        start,end=xy(s["start"]),xy(s["end"])
        nets=list(map(name,s["names"]))
        need(len(set(nets))==len(nets)==2 and start!=end,"pair definition")
        x,y=start
        X,Y=end
        dx,dy=X-x,Y-y
        need(abs(dx)>abs(dy),"use horizontal run longer than offset")
        sign=1 if dx>0 else -1
        n=abs(dy)
        lead=(abs(dx)-n)//2
        need(lead>=pitch and abs(dx)-lead-n>=pitch,"short lead")
        tracks=[]
        for i in range(2):
            # Stagger bends to maintain clearance on 45-degree sections.
            k=lead+(-1 if dy>0 else 1)*i*math.ceil(pitch*(math.sqrt(2)-1)) if n else lead
            path=[(x+sign*j,y+i*pitch+(1 if dy>0 else -1)*min(n,max(0,j-k))) for j in range(abs(dx)+1)]
            zone=draw(path,radius)
            blocked.update(zone)
            tracks.append(dict(net=nets[i],points=[path[j] for j in (0,k,k+n,-1)] if n else [path[0],path[-1]],
                               length=abs(dx)-n+n*math.sqrt(2)))
        out.update(tracks=tracks,skew_cells=0)
    else:
        pitch=number(s["pitch"],2)
        need(pitch%2==0 and pitch<=100,"even pitch required")
        half=pitch//2
        pad,via,wire=[number(s[k],1) for k in ("pad_radius","via_radius","wire_radius")]
        need(max(pad,via,wire)<half,"envelope too large")
        ox,oy=xy(s["origin"])
        rows=s["balls"]
        need(rows and rows[0] and all(len(row)==len(rows[0]) for row in rows),"ragged array")
        balls={}
        for i,row in enumerate(rows):
            for j,net in enumerate(row):
                p=ox+j*pitch,oy+i*pitch
                zone=draw([p],pad)
                blocked.update(zone)
                balls[i,j]=(p,zone,net)
        fan=[]
        for (i,j),(p,own,net) in balls.items():
            if net is None:
                continue
            sx=1 if j*2>=len(rows[0])-1 else -1
            sy=1 if i*2>=len(rows)-1 else -1
            blocked.difference_update(own)
            path=[(p[0]+sx*k,p[1]+sy*k) for k in range(half+1)]
            need(half>pad+via,"via overlaps pad")
            region=draw(path,wire)|draw(path[-1:],via)
            blocked.update(region|own)
            fan.append(dict(net=name(net),ball=[i,j],pad=p,via=path[-1]))
        need(fan,"no active balls")
        out["fanout"]=fan
    return out


def unique(items):
    d=dict(items)
    need(len(d)==len(items),"duplicate JSON key")
    return d


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    try:
        print(json.dumps(draft(json.loads(parser.parse_args().input.read_text(encoding="utf-8-sig"),
                                          object_pairs_hook=unique)),indent=2))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.error(str(exc))
