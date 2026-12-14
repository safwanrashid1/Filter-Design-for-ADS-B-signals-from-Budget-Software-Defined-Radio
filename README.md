# adsb bandpass filter

a 1090 mhz chebyshev bandpass filter for a cheap rtl-sdr.
measure the rf around me, design the filter, then see if planes come in cleaner.

![rf survey](survey/figures/survey.png)

## what's here

| folder | what |
|---|---|
| `survey/` | 50–1700 mhz sweeps, plots, gain tests |
| `baseline/` | 1 hr of dump1090 with no filter |
| `hardware/` | filter pcb gerbers |
| `docs/` | setup notes |

## the board

v1 · 2 layer · 170 × 36 mm · 1.6 mm · kicad 10

to order one, drop [`hardware/adsb-bpf-v1-gerbers.zip`](hardware/adsb-bpf-v1-gerbers.zip) into jlcpcb or pcbway.

## run it

```bash
python survey/plot.py
python survey/gain_0_vs_49.py
python baseline/analyze.py
```

needs `numpy` and `matplotlib`.

## status

- [x] rf survey
- [x] no-filter baseline
- [x] v1 board laid out
- [ ] build + measure
- [ ] before / after
