"""First-order PCB delay, signed skew and resistive reflection estimates."""
import argparse
import json
import math


def number(s):
    x = float(s)
    if not math.isfinite(x) or x < 0:
        raise argparse.ArgumentTypeError("expected finite nonnegative number")
    return x


def positive(s):
    x = number(s)
    if x == 0:
        raise argparse.ArgumentTypeError("expected positive number")
    return x


def segment(s):
    try:
        length, delay = s.split("@")
        return positive(length) * positive(delay)
    except (ValueError, argparse.ArgumentTypeError):
        raise argparse.ArgumentTypeError("segment format: positive mm@ps_per_mm")


def load_value(s):
    return math.inf if s == "open" else number(s)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--path", type=segment, nargs="+", metavar="mm@ps/mm")
    p.add_argument("--other", type=segment, nargs="+", metavar="mm@ps/mm")
    p.add_argument("--edge-ps", type=positive, help="fastest transition in ps")
    p.add_argument("--z0", type=positive, help="line impedance in ohms")
    p.add_argument("--load", type=load_value, help="resistive load in ohms or open")
    p.add_argument("--source", type=number, help="total source resistance in ohms")
    a = p.parse_args()
    if not a.path and (a.other or a.edge_ps or a.z0 is None):
        p.error("supply --path for delay/skew, or --z0 for reflections")
    if (a.z0 is not None) != (a.load is not None or a.source is not None):
        p.error("pair --z0 with --load and/or --source")
    out = {}
    if a.path:
        t = sum(a.path)
        out.update(one_way_ps=t, round_trip_ps=2*t)
        if a.edge_ps:
            out["round_trip_over_edge"] = 2*t/a.edge_ps
        if a.other:
            u = sum(a.other)
            out.update(other_ps=u, path_minus_other_ps=t-u)
    for key, z in [("gamma_load", a.load), ("gamma_source", a.source)]:
        if z is not None:
            out[key] = 1.0 if math.isinf(z) else (z-a.z0)/(z+a.z0)
    if any(not math.isfinite(v) for v in out.values()):
        p.error("values outside numeric range")
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
