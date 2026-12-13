"""First-order sinusoid jitter budget or raw DDR ADC throughput. Standard library."""
import argparse
import json
import math


def pos(s):
    v = float(s)
    if not math.isfinite(v) or v <= 0:
        raise argparse.ArgumentTypeError("expected positive finite value")
    return v


def count(s):
    v = int(s)
    if v <= 0:
        raise argparse.ArgumentTypeError("expected positive integer")
    return v


p = argparse.ArgumentParser(description=__doc__)
m = p.add_subparsers(dest="mode", required=True)
j = m.add_parser("jitter")
j.add_argument("--fin-mhz", type=pos, required=True)
j.add_argument("--rms-fs", type=pos, nargs="+", required=True,
               help="independent RMS contributions, femtoseconds")
j.add_argument("--target-db", type=pos, help="jitter-only SNR target")
d = m.add_parser("ddr")
d.add_argument("--msps", type=pos, required=True, help="per channel")
for name in ("channels", "bits", "lanes"):
    d.add_argument("--" + name, type=count, required=True)
a = p.parse_args()
if a.mode == "jitter":
    t = math.hypot(*a.rms_fs)
    k = 2 * math.pi * a.fin_mhz * 1e-9
    if not 0 < k*t < 1:
        p.error("check units and small-jitter approximation")
    result = dict(total_rms_fs=t, jitter_only_snr_db=-20*math.log10(k*t))
    if a.target_db:
        bound = 10**(-a.target_db/20)/k
        result.update(max_total_rms_fs=bound,
                      additional_independent_fs=math.sqrt((bound-t)*(bound+t)) if bound>=t else None)
else:
    rate = a.msps*a.channels*a.bits
    lane = rate/a.lanes
    result = dict(raw_mbps=rate, per_lane_mbps=lane, ui_ps=1e6/lane,
                  forwarded_ddr_clock_mhz=lane/2)
if any(x is not None and not math.isfinite(x) for x in result.values()):
    p.error("outside numerical range")
print(json.dumps(result, indent=2, allow_nan=False))
