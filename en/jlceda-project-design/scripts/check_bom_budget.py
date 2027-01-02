"""Read-only comparison of a complete purchase list with the original batch cap."""
import csv
import json
import re
import sys
from decimal import Decimal, localcontext
from pathlib import Path


def rows(path, header):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, []) != header.split():
            raise ValueError("wrong columns: " + header)
        for row in reader:
            if len(row) != len(header.split()) or any(not x or x.strip() != x for x in row):
                raise ValueError(f"{path} line {reader.line_num}: missing/extra field")
            yield row


def count(s, minimum=0):
    if not re.fullmatch("[0-9]{1,10}", s) or int(s) < minimum:
        raise ValueError("invalid quantity: " + s)
    return int(s)


def money(s):
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,9})?", s):
        raise ValueError("invalid amount: " + s)
    return Decimal(s)


def check(base, quote):
    (project, currency, scope, units, cap, origin), = rows(
        base, "project currency scope units cap origin")
    n, limit = count(units, 1), money(cap)
    if limit <= 0:
        raise ValueError("missing positive initial cap")
    seen, parts, issues, costs = set(), 0, [], {}
    header = "project currency scope units kind sku per_set spare moq pack stock price source"
    for p, c, s, u, kind, sku, qty, spare, moq, pack, stock, price, source in rows(quote, header):
        if (p,c,s,u) != (project,currency,scope,units):
            raise ValueError("project, currency, scope or batch changed")
        if sku.casefold() in seen:
            raise ValueError("aggregate duplicate SKU: " + sku)
        seen.add(sku.casefold())
        if kind == "part":
            parts += 1
            lot = count(pack, 1)
            need = n * count(qty, 1) + count(spare)
            buy = ((max(need, count(moq)) + lot - 1) // lot) * lot
            if stock == "?":
                issues.append([sku, "unknown stock"])
            elif count(stock) < buy:
                issues.append([sku, "short", buy-int(stock)])
        elif kind == "fee" and (qty,spare,moq,pack,stock)==("-","-","-","-","-"):
            buy = 1
        else:
            raise ValueError("invalid kind or fee fields")
        if source in ("?", "-"):
            issues.append([sku, "missing evidence"])
        if price == "?" or money(price) == 0:
            issues.append([sku, "unverified price"])
            costs[sku] = (buy, None)
        else:
            costs[sku] = (buy, money(price)*buy)
    if not parts:
        raise ValueError("no parts")
    total = sum((v for _,v in costs.values() if v is not None), Decimal(0))
    return dict(status="OVER_INITIAL" if total > limit else "REVIEW" if issues else "WITHIN_INITIAL",
                project=project, currency=currency, scope=scope, units=n, origin=origin,
                initial=limit, known_total=total, known_minus_initial=total-limit,
                issues=issues, buy_and_cost=costs)


if __name__ == "__main__":
    try:
        if len(sys.argv) != 3:
            raise ValueError("usage: check_bom_budget.py initial.csv current.csv")
        with localcontext() as ctx:
            ctx.prec = 64
            result = check(*sys.argv[1:])
        print(json.dumps(result, default=str))
        sys.exit(0 if result["status"] == "WITHIN_INITIAL" else 1)
    except (OSError, ValueError, csv.Error) as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(2)
