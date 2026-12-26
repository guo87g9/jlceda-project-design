"""Read synchronized low-voltage rail samples and report margins. Standard library."""
import argparse
import csv
import json
import sys
from decimal import Decimal as D, DecimalException
from pathlib import Path

def number(value):
    x = D(value)
    if not x.is_finite() or abs(x) > D('1e12') or (x and x.adjusted() < -12):
        raise ValueError("invalid number")
    return x

def check(path, low, high, error, vin_req, max_step):
    if not (0 < low < high and error >= 0 and vin_req > 0 and max_step > 0):
        raise ValueError("invalid limits")
    hits = {}
    prev = None
    step = D(0)
    n = 0
    def minimum(name, margin, sample):
        if name not in hits or margin < hits[name]["margin_v"]:
            hits[name] = {"margin_v":margin, "sample":sample,
                          "status":"FAIL" if margin < 0 else "REVIEW" if margin == 0 else "PASS"}
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader = csv.reader(f,strict=True)
        names = ["us","vin_v","out_v","load_v"]
        if next(reader,None) != names:
            raise ValueError("expected "+",".join(names))
        for row in reader:
            try:
                t,vin,out,load = map(number,row)
            except (DecimalException,ValueError) as exc:
                raise ValueError("invalid CSV line "+str(reader.line_num)) from exc
            if prev is not None:
                if t <= prev:
                    raise ValueError("time must increase at line "+str(reader.line_num))
                step = max(step,t-prev)
            prev = t
            n += 1
            sample = dict(zip(names,(t,vin,out,load)))
            sample["out_minus_load_v"] = out-load
            minimum("vin_floor",vin-error-vin_req,sample)
            minimum("load_floor",load-error-low,sample)
            minimum("load_ceiling",high-error-load,sample)
    if n < 2:
        raise ValueError("need at least two samples")
    status = {v["status"] for v in hits.values()}
    verdict = "FAIL" if "FAIL" in status else "REVIEW" if "REVIEW" in status or step>max_step else "PASS"
    return dict(status=verdict,rows=n,largest_gap_us=step,gap_exceeded=step>max_step,
                limits=dict(load_min_v=low,load_max_v=high,vin_required_v=vin_req,
                            error_v=error,max_gap_us=max_step),checks=hits)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path)
    for key in ("low","high","error","vin-required","max-gap-us"):
        p.add_argument("--"+key,required=True)
    args = p.parse_args()
    try:
        result=check(args.csv,*map(number,(args.low,args.high,args.error,args.vin_required,args.max_gap_us)))
    except (ValueError,DecimalException,OSError,csv.Error) as exc:
        print(json.dumps({"error":str(exc)}))
        sys.exit(2)
    print(json.dumps(result,default=str,indent=2))
    sys.exit(int(result["status"]!="PASS"))
