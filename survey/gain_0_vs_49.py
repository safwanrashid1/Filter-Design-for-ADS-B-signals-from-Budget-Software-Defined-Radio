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

f_lo, p_lo = load(data('survey_g0.csv'))
f_hi, p_hi = load(data('survey_g49.csv'))

n = min(len(f_lo), len(f_hi))
f, p_lo, p_hi = f_lo[:n], p_lo[:n], p_hi[:n]

# normalize each scan to its OWN noise floor -> compares shape, not level
lo_n = p_lo - np.median(p_lo)
hi_n = p_hi - np.median(p_hi)
diff = hi_n - lo_n

fig, ax = plt.subplots(2, 1, figsize=(13, 7), sharex=True)

ax[0].plot(f, lo_n, lw=0.8, label='gain 0 dB', color='tab:blue')
ax[0].plot(f, hi_n, lw=0.8, label='gain 49 dB', color='tab:red', alpha=0.75)
ax[0].set_ylabel('dB above own noise floor')
ax[0].set_title('Normalized spectra - overlap means linear operation')
ax[0].legend()
ax[0].grid(alpha=0.3)

ax[1].plot(f, diff, lw=0.8, color='tab:purple')
ax[1].axhline(0, color='k', lw=0.8)
ax[1].axhline(3, color='gray', ls='--', lw=0.8)
ax[1].axhline(-3, color='gray', ls='--', lw=0.8)
ax[1].axvline(1090, color='green', ls='--', lw=1.2)
ax[1].set_xlabel('Frequency (MHz)')
ax[1].set_ylabel('delta (high - low), dB')
ax[1].set_title('Deviation from linear - excursions indicate nonlinearity')
ax[1].grid(alpha=0.3)

plt.tight_layout()
plt.savefig(out('gain_0_vs_49.png'), dpi=150)

print(f'noise floor   g0: {np.median(p_lo):6.1f} dB    g49: {np.median(p_hi):6.1f} dB')
print(f'actual gain delta: {np.median(p_hi) - np.median(p_lo):.1f} dB  (nominal 49)')
print(f'max positive excursion: {diff.max():+.1f} dB at {f[diff.argmax()]:.0f} MHz')
print(f'max negative excursion: {diff.min():+.1f} dB at {f[diff.argmin()]:.0f} MHz')
print(f'RMS deviation: {np.sqrt(np.mean(diff**2)):.2f} dB')

band = (f > 1000) & (f < 1200)
print(f'\nmean deviation 1000-1200 MHz: {diff[band].mean():+.2f} dB')
