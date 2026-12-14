import os
import sys
from collections import Counter

fn = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'baseline_g49.log')
msgs, icaos, df_counts, lengths = 0, Counter(), Counter(), Counter()

for line in open(fn):
    line = line.strip()
    if not line.startswith('*'):
        continue
    msgs += 1
    h = line.strip('*;')
    lengths[len(h)] += 1
    if len(h) >= 8:
        df = int(h[0:2], 16) >> 3
        df_counts[df] += 1
        if df in (11, 17, 18):
            icaos[h[2:8]] += 1

print(f'BASELINE SUMMARY  ({fn})')
print(f'  total messages : {msgs}')
print(f'  unique aircraft: {len(icaos)}')
print(f'  msgs/minute    : {msgs/60:.1f}')
print(f'  msgs/second    : {msgs/3600:.1f}')

print(f'\nmessage length (hex chars):')
for L, n in sorted(lengths.items()):
    bits = L * 4
    print(f'  {L:3d} chars ({bits:3d} bits): {n:7d}  ({100*n/msgs:5.1f}%)')

print(f'\nmessage types (DF):')
for df, n in sorted(df_counts.items(), key=lambda x: -x[1]):
    print(f'  DF{df:2d}: {n:7d}  ({100*n/msgs:5.1f}%)')

print(f'\ntop 10 aircraft by message count:')
for icao, n in icaos.most_common(10):
    print(f'  {icao}: {n}')

print(f'\naircraft seen only once (weak/distant): '
      f'{sum(1 for v in icaos.values() if v == 1)}')
