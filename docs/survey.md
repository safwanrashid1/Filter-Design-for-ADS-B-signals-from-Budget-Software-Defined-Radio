# RF Environment Survey — Data Sheet

**Project:** 1090 MHz ADS-B Front-End Bandpass Filter
**Purpose:** Characterize site interference to derive a measured filter specification
**Date:** 2026-08-15, 23:09 PDT
**Location:** _(record: address / room / antenna position)_

---

## 1. Measurement Configuration

| Parameter | Value |
|---|---|
| Receiver | Nooelec NESDR SMArt v5 (SN 88303105) |
| Tuner IC | Rafael Micro R820T |
| Demodulator IC | RTL2832U |
| Antenna | _(record: type, length, position, orientation)_ |
| Host | Linux, `rtl_power` (rtl-sdr package) |
| Sweep range | 50 – 1700 MHz |
| Bin width | 1 MHz (1650 frequency hops) |
| Integration interval | 5 s |
| Duration | ~2 min (2 complete passes, 3300 CSV rows) |
| Tuner gain | **29.7 dB** (requested 30.0; snapped to nearest supported value) |
| Sample rate | 1.000 MS/s |
| Sample loss | 0 ppm (validated with `rtl_test` over several minutes) |

### Command

```bash
rtl_power -f 50M:1700M:1M -g 30 -i 5 -e 2m quick.csv
```

### Known limitations

- **Amplitude is uncalibrated.** Values are relative to the receiver's internal
  scale, not absolute dBm. All results are therefore reported as
  **dB above the measured noise floor**. Absolute power would require
  calibration against a known reference source.
- **Crop parameter did not parse** (`Cropping by: 0.00%` despite `-c`).
  Mild hop-edge scalloping ripple may be present in the raw trace.
- **PLL unlock reported** near the low end of the sweep; the R820T cannot tune
  below ~24 MHz, so bins below ~80 MHz should be treated as unreliable.
- **Two passes only.** Intermittent/bursty sources (pagers, land mobile) may be
  under-represented. See open item #2.

### Measured noise floor

**Median across sweep: −18.0 dB** (internal scale)

---

## 2. Identified Interferers

| # | Freq (MHz) | Peak (dB) | Above floor (dB) | Linear power ratio | Likely source |
|---|---|---|---|---|---|
| 1 | **98.0** | 20.8 | **38.8** | 7,586× | FM broadcast |
| 2 | **860.0** | 18.7 | **36.7** | 4,677× | Cellular (850 band) |
| 3 | 573.0 | 16.4 | 34.4 | 2,754× | UHF TV broadcast |
| 4 | 631.0 | 15.8 | 33.8 | 2,399× | UHF TV broadcast |
| 5 | 735.0 | 15.1 | 33.2 | 2,089× | Cellular 700 band / TV |
| 6 | 137.0 | 14.4 | 32.4 | 1,738× | VHF / NOAA weather satellite |
| 7 | 602.0 | 13.3 | 31.3 | 1,349× | UHF TV broadcast |
| 8 | 461.0 | 11.9 | 29.9 | 977× | UHF land mobile |

### Aggregate power

The tuner front end is wideband — the LNA and mixer see the **sum** of all
signals simultaneously, not any one in isolation.

| Quantity | Linear ratio | dB above floor |
|---|---|---|
| **All 8 interferers combined** | **23,569×** | **+43.7 dB** |
| Excluding FM (98 MHz) | 15,983× | +42.0 dB |

Note that removing the single strongest source only reduces the aggregate by
1.7 dB — the interference is broadly distributed, not dominated by one emitter.

### Target band

**No signal at 1090 MHz appears in the top 8.** The ADS-B band is not locally
dominated by a strong emitter, which is the expected and desired condition.

---

## 3. Spectral Distance Analysis

Filter rejection difficulty depends on distance measured in **fractional
bandwidth**, not absolute frequency separation. With f₀ = 1090 MHz and 5%
fractional bandwidth, the passband is **54.5 MHz** wide.

| Freq (MHz) | Δf (MHz) | Bandwidths away | Octaves away | Rejection difficulty |
|---|---|---|---|---|
| **860.0** | 230 | **4.22** | 0.34 | **← binding constraint** |
| 735.0 | 355 | 6.51 | 0.57 | moderate |
| 631.0 | 459 | 8.42 | 0.79 | easy |
| 602.0 | 488 | 8.95 | 0.86 | easy |
| 573.0 | 517 | 9.49 | 0.93 | easy |
| 461.0 | 629 | 11.54 | 1.24 | easy |
| 137.0 | 953 | 17.49 | 2.99 | trivial |
| 98.0 | 992 | 18.20 | 3.48 | trivial |

### Key finding

**The strongest signal is not the design driver.** FM broadcast at 98 MHz is the
loudest source (+38.8 dB) but sits 18 bandwidths from the passband and will be
attenuated effortlessly by any reasonable filter.

**860 MHz cellular is the constraint**: nearly as strong (+36.7 dB, only 2.1 dB
below FM) but more than 4× closer in fractional terms. This single number
determines the required filter order.

---

## 4. Predicted Filter Performance

Theoretical rejection for a Chebyshev bandpass, 0.1 dB ripple, 5% FBW,
computed via the standard bandpass-to-lowpass frequency transformation.

| Freq (MHz) | BWs away | Required (dB) | n=3 predicted (dB) | n=5 predicted (dB) | Margin at n=3 |
|---|---|---|---|---|---|
| 98.0 | 18.20 | 40 | 136 | 242 | +96 dB |
| 137.0 | 17.49 | 30 | 127 | 227 | +97 dB |
| 461.0 | 11.54 | 30 | 91 | 167 | +61 dB |
| 573.0 | 9.49 | 30 | 82 | 152 | +52 dB |
| 602.0 | 8.95 | 30 | 80 | 148 | +50 dB |
| 631.0 | 8.42 | 30 | 77 | 144 | +47 dB |
| 735.0 | 6.51 | 30 | 68 | 129 | +38 dB |
| **860.0** | **4.22** | **30** | **54** | 106 | **+24 dB** |

### Order selection conclusion

**3rd order is sufficient with substantial margin.** Even the worst case
(860 MHz) clears the requirement by 24 dB.

Increasing to 5th order would add roughly 60–80% more insertion loss — a
**direct noise-figure penalty** in a receiver front end — to purchase rejection
that the measured environment does not require. Order 3 is selected on the basis
of this analysis, not convenience.

> **Caveat on the predictions above.** These are ideal-response calculations.
> Real filters plateau at roughly 40–60 dB of rejection due to package
> parasitics, PCB coupling, connector leakage, and radiation. The predicted
> 136 dB at FM should be read as *"the filter is not the limiting factor at this
> frequency"* rather than as an achievable measured number.

---

## 5. Derived Filter Specification

Every requirement below traces to a measurement in §2–3 or a substrate
constraint in §6.

### Electrical

| Parameter | Target | Justification |
|---|---|---|
| Center frequency f₀ | 1090 MHz | ADS-B / Mode S downlink |
| Passband | 1063 – 1117 MHz | 5% FBW (see note below) |
| Fractional bandwidth | 5% | Widened from 4% to absorb FR-4 εr tolerance (±2.5% → ±27 MHz f₀ shift) |
| Order | 3 | Meets worst-case rejection (860 MHz) with 24 dB margin |
| Response type | Chebyshev, 0.1 dB ripple | Standard; passband ripple is irrelevant for a receiver front end |
| Insertion loss (in band) | < 3.0 dB | FR-4 Qu ≈ 50; relaxed from 2.5 dB to remain realistic |
| Return loss (in band) | > 15 dB | VSWR < 1.43 |
| **Rejection @ 860 MHz** | **> 30 dB** | **Measured +36.7 dB interferer, 4.22 BW away — binding constraint** |
| Rejection @ 461–735 MHz | > 30 dB | Measured +30 to +33 dB cluster (5 sources) |
| Rejection @ 98 MHz | > 40 dB | Measured +38.8 dB, strongest single source |
| Port impedance | 50 Ω | Matches SDR input and VNA reference |

### Physical / process

| Parameter | Choice | Rationale |
|---|---|---|
| Substrate | FR-4, 1.6 mm | Cost (~$10/board) enables design iteration; tolerance analysis is itself a deliverable |
| εr (nominal) | 4.4 ± 0.2 | Uncontrolled RF parameter — drives the FBW widening decision |
| Loss tangent | ~0.02 | Limits resonator Qu to ~50; sets the insertion-loss floor |
| Copper | 1 oz (35 µm) | Standard process |
| Topology | Hairpin (folded λg/2) | Straight edge-coupled would require a ~151 mm board; hairpin folds to ~50 × 40 mm |
| Connectors | SMA female ×2 | VNA-compatible for S-parameter measurement |
| Fab | JLCPCB standard (min trace/gap 0.127 mm) | Constrains minimum achievable coupling gap |

### Derived design parameters (Chebyshev n=3, 0.1 dB, FBW = 0.05)

```
Prototype values:  g0 = 1.0000
                   g1 = 1.0316
                   g2 = 1.1474
                   g3 = 1.0316
                   g4 = 1.0000

Coupling coeffs:   k12 = k23 = 0.0460
External Q:        Qe1 = Qe3 = 20.6
```

These four numbers are the complete design target. All subsequent EM work
consists of finding the physical geometry (coupling gap, feed tap height) that
realizes them.

---

## 6. Status and Open Items

### Established by this survey

Strong out-of-band energy is present at the antenna — eight sources totaling
**+43.7 dB above the noise floor** in aggregate. The premise of the project
holds: there is real out-of-band energy for a filter to remove.

### NOT yet established

That this energy is actually driving the R820T front end into **compression**.
The presence of strong signals is *necessary but not sufficient* — a receiver
with adequate dynamic range would tolerate them without degradation. This gap
is closed by open item #1.

### Open items

| # | Action | Purpose | Command / method |
|---|---|---|---|
| 1 | Gain-comparison scans | **Direct evidence of compression** — look for intermodulation products appearing at high gain that are absent at low gain | `rtl_power -f 50M:1700M:4M -g 0 -i 10 -e 5m survey_g0.csv` and same with `-g 49` |
| 2 | 30-minute survey, 1 MHz bins | Report-quality averaged figure; catch intermittent/bursty sources missed in 2 passes | `rtl_power -f 50M:1700M:1M -g 30 -i 10 -e 30m survey.csv` |
| 3 | ADS-B baseline, 1 hour | "Before" metrics for the eventual A/B comparison | `dump1090-fa` — log msg/min, CRC pass %, unique ICAOs, max range |
| 4 | Record antenna details | The survey characterizes the environment *as seen through this antenna*; the after-test must use an identical setup or the comparison is invalid | documentation |

### Interpreting item #1

If the spectrum simply scales uniformly between gain 0 and gain 49, the front
end is operating linearly and the filter's benefit will be limited.

If **new peaks appear at high gain** — energy at frequencies where no
transmitter exists — those are intermodulation products generated inside the
tuner by its own nonlinearity. That is the smoking gun, and it converts
*"strong signals exist"* into *"strong signals are measurably degrading my
receiver."*

---

## Appendix A — Setup Notes for Reproduction

| Issue encountered | Resolution |
|---|---|
| Device did not enumerate through USB hub / USB-C AV adapter | Required a direct laptop USB port. RTL-SDR dongles draw significant current and are unreliable behind passive hubs. |
| Kernel DVB-T driver claims the device | `dvb_usb_rtl28xxu`, `rtl2832`, `rtl2830` loaded. librtlsdr auto-detaches, but blacklist permanently to avoid a race during long unattended captures. |
| `-c 20%` and `-c 20` both rejected | This build expects a fraction (`-c 0.2`); the flag still reported 0.00%, so cropping was abandoned. |
| Bracketed-paste escape characters in terminal | Paste with Ctrl+Shift+V in Konsole to avoid `^[[200~` corruption. |

### Blacklist command

```bash
echo -e 'blacklist dvb_usb_rtl28xxu\nblacklist rtl2832\nblacklist rtl2830' \
  | sudo tee /etc/modprobe.d/blacklist-rtl.conf
sudo modprobe -r dvb_usb_rtl28xxu dvb_usb_v2 rtl2832
```

---

## Appendix B — Raw Data Reference

| File | Contents |
|---|---|
| `quick.csv` | 3300 rows, 2 complete passes, gain 29.7 dB |
| `survey.png` | Peak-hold and average spectrum plot |
| `plot_survey.py` | CSV reshaping and plotting script |

### CSV format

```
date, time, freq_low, freq_high, bin_width, n_samples, dB, dB, ...
2026-08-15, 23:09:19, 50000000, 51000000, 1000000.00, 1, -17.75, -17.75
```

Each row is one frequency **chunk** of one time slice — not a complete sweep.
Reshaping is required before plotting.
