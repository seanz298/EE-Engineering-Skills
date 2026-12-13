"""Check a single reset-free AXI4-Stream trace, sampled on every clock edge."""
import argparse
import csv
import json
import sys

def positive(s):
    n = int(s)
    if n <= 0:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return n

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("csv")
p.add_argument("--width-bytes", type=positive, required=True)
p.add_argument("--packet-bytes", type=positive)
p.add_argument("--packets", type=positive)
a = p.parse_args()
if a.width_bytes > 1024:
    p.error("unsupported data width")

def word(cell, bits=None):
    s = cell.strip().lower()
    n = int(s, 0 if s.startswith(("0x","0b")) else 10)
    if n < 0 or (bits is not None and n.bit_length() > bits):
        raise ValueError("value out of range: "+cell)
    return n

def check(f):
    rows = csv.DictReader(f, strict=True)
    fields = ["cycle","valid","ready","data","keep","last"]
    if sorted(rows.fieldnames or []) != sorted(fields):
        p.error("header must contain exactly "+",".join(fields))
    previous = pending = None
    beats = size = total = packets = stall = longest = cycles = errors = 0
    examples = []
    in_frame = False
    def fail(msg):
        nonlocal errors
        errors += 1
        if len(examples)<12:
            examples.append({"cycle":previous,"error":msg})
    for row in rows:
        if None in row or None in row.values():
            p.error(f"line {rows.line_num}: wrong column count")
        c = word(row["cycle"])
        if previous is not None and previous+1 != c:
            p.error(f"non-contiguous cycle {c}")
        previous = c
        cycles += 1
        valid, ready = word(row["valid"],1), word(row["ready"],1)
        if not valid:
            if pending is not None:
                fail("valid withdrawn during stall")
            pending = None
            stall = 0
            continue
        data = word(row["data"],8*a.width_bytes)
        keep = word(row["keep"],a.width_bytes)
        last = word(row["last"],1)
        mask = sum(255 << (8*i) for i in range(a.width_bytes) if keep & (1<<i))
        current = data & mask, keep, last
        if pending is not None and pending != current:
            fail("valid bytes, keep or last changed before acceptance")
        if not ready:
            pending = current
            stall += 1
            longest = max(longest, stall)
            continue
        pending = None
        stall = 0
        beats += 1
        size += bin(keep).count("1")
        total += bin(keep).count("1")
        in_frame = not last
        if last:
            packets += 1
            if a.packet_bytes is not None and size != a.packet_bytes:
                fail(f"packet {packets} length {size}, expected {a.packet_bytes}")
            size = 0
    incomplete = in_frame or pending is not None or not beats
    if a.packets is not None and (packets > a.packets or (not incomplete and packets != a.packets)):
        fail(f"{packets} complete packets, expected {a.packets}")
    status = "violation" if errors else "incomplete" if incomplete else "checks_passed"
    print(json.dumps(dict(status=status, cycles=cycles, beats=beats, valid_bytes=total,
                          packets=packets, longest_stall_cycles=longest,
                          incomplete_tail=incomplete, errors=errors, examples=examples), indent=2))
    return 1 if errors else 3 if incomplete else 0

try:
    if a.csv == "-":
        sys.exit(check(sys.stdin))
    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        sys.exit(check(f))
except (OSError, ValueError, csv.Error) as exc:
    p.error(str(exc))
