import os
here = os.path.dirname(os.path.abspath(__file__))
data = lambda n: os.path.join(here, "data", n)
out = lambda n: os.path.join(here, "figures", n)

import csv
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

def load(fn):
    fp = defaultdict(list)
    with open(fn) as f:
        for row in csv.reader(f):
            if len(row) < 7:
                continue
            lo, step = float(row[2]), float(row[4])
            for i, v in enumerate(x for x in row[6:] if x.strip()):
                fp[lo + i * step].append(float(v))
    fr = np.array(sorted(fp))
    return fr / 1e6, np.array([np.mean(fp[f]) for f in fr])

f_a, p_a = load(data('survey_g25.csv'))   # 25 dB
f_b, p_b = load(data('survey_g49b.csv'))  # 49 dB

n = min(len(f_a), len(f_b))
f, p_a, p_b = f_a[:n], p_a[:n], p_b[:n]

# raw gain difference at each frequency = tuner gain curve + any nonlinearity
raw_delta = p_b - p_a

# the tuner's smooth gain-vs-frequency response (slow variation)
k = 51
kern = np.ones(k) / k
smooth = np.convolve(raw_delta, kern, mode='same')

# residual: what's left after removing the smooth gain curve
resid = raw_delta - smooth

# normalized shapes, for reference
a_n = p_a - np.median(p_a)
b_n = p_b - np.median(p_b)

fig, ax = plt.subplots(3, 1, figsize=(13, 10), sharex=True)

ax[0].plot(f, a_n, lw=0.8, color='tab:blue', label='gain 25 dB')
ax[0].plot(f, b_n, lw=0.8, color='tab:red', alpha=0.75, label='gain 49 dB')
ax[0].set_ylabel('dB above own floor')
ax[0].set_title('Normalized spectra')
ax[0].legend(); ax[0].grid(alpha=0.3)

ax[1].plot(f, raw_delta, lw=0.8, color='tab:gray', label='measured delta')
ax[1].plot(f, smooth, lw=1.6, color='tab:orange', label='tuner gain curve (smoothed)')
ax[1].axhline(24, color='k', ls=':', lw=1, label='nominal 24 dB')
ax[1].set_ylabel('delta, dB')
ax[1].set_title('Gain difference: smooth trend = tuner response, not nonlinearity')
ax[1].legend(); ax[1].grid(alpha=0.3)

ax[2].plot(f, resid, lw=0.8, color='tab:purple')
ax[2].axhline(0, color='k', lw=0.8)
ax[2].axhline(2, color='gray', ls='--', lw=0.8)
ax[2].axhline(-2, color='gray', ls='--', lw=0.8)
ax[2].axvline(1090, color='green', ls='--', lw=1.5)
ax[2].set_xlabel('Frequency (MHz)')
ax[2].set_ylabel('residual, dB')
ax[2].set_title('Residual after removing gain curve - THIS is the nonlinearity test')
ax[2].grid(alpha=0.3)

plt.tight_layout()
plt.savefig(out('gain_25_vs_49.png'), dpi=150)

print(f'noise floor  g25: {np.median(p_a):6.1f}   g49: {np.median(p_b):6.1f}')
print(f'median gain delta: {np.median(raw_delta):.1f} dB  (nominal 24)')
print(f'RMS residual (all band): {np.sqrt(np.mean(resid**2)):.2f} dB')

band = (f > 1000) & (f < 1200)
print(f'\n--- ADS-B band (1000-1200 MHz) ---')
print(f'mean residual:  {resid[band].mean():+.2f} dB')
print(f'max residual:   {resid[band].max():+.2f} dB at {f[band][resid[band].argmax()]:.0f} MHz')
print(f'RMS residual:   {np.sqrt(np.mean(resid[band]**2)):.2f} dB')

# check known interferers for compression
print(f'\n--- residual at known interferers ---')
for target in [98, 137, 461, 573, 602, 631, 735, 860]:
    i = np.argmin(np.abs(f - target))
    print(f'{target:5d} MHz: {resid[i]:+6.2f} dB')
