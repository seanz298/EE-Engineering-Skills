"""Constrained-deadline uniprocessor fixed-priority response-time screen."""
import argparse
import json

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("task", nargs="+", help="highest priority first: name,C,T[,D[,B]] in integer us")
args = p.parse_args()
tasks = []
names = set()
results = []
for spec in args.task:
    fields = spec.split(",")
    name = fields[0].strip()
    if len(fields) not in (3, 4, 5) or not name or name in names:
        p.error("provide a unique name and C,T[,D[,B]]")
    try:
        c, t, *rest = map(int, fields[1:])
    except ValueError:
        p.error("times must be integer microseconds")
    d = rest[0] if rest else t
    b = rest[1] if len(rest) == 2 else 0
    if min(c, t, d) <= 0 or b < 0 or d > t:
        p.error("require C,T > 0, 0 < D <= T, B >= 0")
    names.add(name)
    base = c + b
    r = base
    row = {"task": name, "deadline_us": d}
    for _ in range(100000):
        if r > d:
            row.update(status="exceeds_budget", first_overrun_iterate_us=r)
            break
        new = base + sum(((r + period - 1)//period)*cost for cost, period in tasks)
        if new == r:
            row.update(status="within_model", response_bound_us=r, slack_us=d-r)
            break
        r = new
    else:
        row.update(status="inconclusive")
    results.append(row)
    tasks.append((c,t))
print(json.dumps({"utilization":sum(c/t for c,t in tasks),"results":results}, ensure_ascii=False, indent=2))
