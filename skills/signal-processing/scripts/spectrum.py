"""Single-channel one-sided FFT, calibrated sinusoid amplitude and periodogram."""
import argparse
import csv
import json
import math
import sys
try:
    import numpy as np
except ImportError:
    sys.exit("Requires NumPy. Use a Python environment with NumPy installed.")

def finite(s):
    v = float(s)
    if not math.isfinite(v):
        raise argparse.ArgumentTypeError("number must be finite")
    return v

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("file", help="real CSV or - for stdin")
p.add_argument("--fs", type=finite, required=True, help="sample rate in Hz")
p.add_argument("--column", type=int, default=0)
p.add_argument("--skip", type=int, default=0)
p.add_argument("--zero", type=finite, default=0.0)
p.add_argument("--scale", type=finite, default=1.0)
p.add_argument("--unit", default="counts")
p.add_argument("--window", choices=["hann","rect"], default="hann")
p.add_argument("--keep-mean", action="store_true")
p.add_argument("--band", type=finite, nargs=2, metavar=("LOW","HIGH"))
p.add_argument("--out", help="write spectrum to a new CSV file")
a = p.parse_args()
if a.fs <= 0 or a.column < 0 or a.skip < 0 or a.scale == 0:
    p.error("require fs>0, nonnegative column and skip, nonzero scale")
if a.band and not 0 <= a.band[0] <= a.band[1] <= a.fs/2:
    p.error("require 0 <= LOW <= HIGH <= fs/2")

def read(f):
    reader = csv.reader(f, strict=True)
    for i,row in enumerate(reader):
        if i < a.skip:
            continue
        try:
            v = float(row[a.column])
            if not math.isfinite(v):
                raise ValueError
        except (ValueError, IndexError):
            p.error(f"invalid or missing real sample at CSV row {i+1}")
        yield v

def analyze(f):
    x = (np.fromiter(read(f),dtype=np.float64) - a.zero)*a.scale
    n = len(x)
    if n < 4:
        p.error("need at least four samples")
    mean = float(x.mean())
    rms = float(np.sqrt(np.mean(x*x)))
    if a.keep_mean:
        y = x
    else:
        y = x-mean
    w = np.ones(n) if a.window == "rect" else np.hanning(n+1)[:-1]
    sw, sw2 = w.sum(), (w*w).sum()
    df = a.fs/n
    freq = np.arange(n//2+1)*df
    if not n%2:
        freq[-1] = a.fs/2
    mag = np.abs(np.fft.rfft(y*w))
    factor = np.full(mag.shape,2.0)
    factor[0] = 1
    if not n%2:
        factor[-1] = 1
    amp = factor*mag/sw
    psd = factor*mag**2/(a.fs*sw2)
    if not np.isfinite(psd).all() or not np.isfinite(amp).all():
        p.error("numeric overflow")
    k = int(np.argmax(amp[1:]))+1
    peak = None
    if amp[k] > 32*np.finfo(float).eps*rms and x.min()!=x.max():
        peak = dict(bin=k, hz=float(freq[k]), amplitude_peak=float(amp[k]))
    result = dict(n=n, fs_hz=a.fs, unit=a.unit, window=a.window,
                  removed_mean=not a.keep_mean, mean=mean, rms=rms, bin_hz=df,
                  enbw_hz=float(a.fs*sw2/sw**2), dominant_non_dc_bin=peak,
                  window_weighted_rms=float(np.sqrt(psd.sum()*df)))
    if a.band:
        lo, hi = a.band
        tol = 8*np.finfo(float).eps*a.fs
        sel = (freq>=lo-tol)&(freq<=hi+tol)
        if not sel.any():
            p.error("no bin centers in band")
        result.update(band_hz=a.band, bins_in_band=int(sel.sum()),
                      band_rms=float(np.sqrt(psd[sel].sum()*df)))
    output = json.dumps(result,indent=2,allow_nan=False,ensure_ascii=False)
    if a.out:
        with open(a.out,"x",newline="",encoding="utf-8") as dst:
            writer = csv.writer(dst)
            writer.writerow(["frequency_hz","amplitude_peak","psd_per_hz"])
            writer.writerows(zip(freq,amp,psd))
    print(output)

try:
    with np.errstate(over="raise",invalid="raise",divide="raise"):
        if a.file == "-":
            analyze(sys.stdin)
        else:
            with open(a.file,encoding="utf-8-sig",newline="") as f:
                analyze(f)
except (OSError, csv.Error, ArithmeticError, ValueError) as exc:
    p.error(str(exc))
