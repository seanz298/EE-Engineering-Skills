"""Print 100 ms of synthetic data in volts, sampled at 48 kSa/s."""
from math import sin, pi
for i in range(4800):
    print(1.65 + 0.2*sin(2*pi*1000*i/48000))
