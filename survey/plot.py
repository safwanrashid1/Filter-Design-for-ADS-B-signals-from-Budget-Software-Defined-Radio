import os
here = os.path.dirname(os.path.abspath(__file__))
data = lambda n: os.path.join(here, "data", n)
out = lambda n: os.path.join(here, "figures", n)

import csv, sys
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

fn = sys.argv[1] if len(sys.argv) > 1 else data('quick.csv')

# accumulate all power readings per frequency
freq_power = defaultdict(list)

with open(fn) as f:
    for row in csv.reader(f):
        if len(row) < 7:
            continue
        f_low  = float(row[2])
        f_step = float(row[4])
        vals   = [float(v) for v in row[6:] if v.strip()]
        for i, v in enumerate(vals):
            freq_power[f_low + i * f_step].append(v)

freqs = np.array(sorted(freq_power))
avg   = np.array([np.mean(freq_power[f]) for f in freqs])
peak  = np.array([np.max(freq_power[f])  for f in freqs])
mhz   = freqs / 1e6

fig, ax = plt.subplots(figsize=(13, 5))
ax.plot(mhz, peak, lw=0.7, color='tab:red',  alpha=0.6, label='peak hold')
ax.plot(mhz, avg,  lw=0.9, color='tab:blue', label='average')

# mark the bands that matter
bands = [(88, 108, 'FM broadcast'), (700, 800, 'cellular'),
         (824, 894, 'cellular'), (1710, 1700, ''), (1090, 1090, 'ADS-B')]
for lo, hi, name in bands:
    if not name: continue
    if lo == hi:
        ax.axvline(lo, color='green', ls='--', lw=1.2)
        ax.text(lo, ax.get_ylim()[1], f' {name}', color='green',
                fontsize=9, va='top', rotation=90)
    else:
        ax.axvspan(lo, hi, alpha=0.12, color='orange')
        ax.text((lo+hi)/2, avg.max(), name, ha='center', fontsize=8, color='darkorange')

noise = np.median(avg)
ax.axhline(noise, color='gray', ls=':', lw=1, label=f'median floor ({noise:.1f} dB)')

ax.set_xlabel('Frequency (MHz)'); ax.set_ylabel('Power (dB)')
ax.set_title('RF environment survey — Nooelec NESDR SMArt v5, gain 29.7 dB')
ax.legend(); ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(out('survey.png'), dpi=150)
print(f'saved survey.png  |  median floor: {noise:.1f} dB')

# report the strongest peaks
order = np.argsort(peak)[::-1]
seen, top = [], []
for i in order:
    if any(abs(mhz[i] - s) < 20 for s in seen):   # dedupe nearby bins
        continue
    seen.append(mhz[i]); top.append((mhz[i], peak[i], peak[i] - noise))
    if len(top) == 8: break

print(f'\n{"freq (MHz)":>12} {"peak dB":>9} {"above floor":>12}')
for f_, p_, d_ in top:
    print(f'{f_:12.1f} {p_:9.1f} {d_:12.1f}')
