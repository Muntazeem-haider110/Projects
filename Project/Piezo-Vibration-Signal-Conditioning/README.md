# Piezo Vibration Signal-Conditioning Circuit

A band-pass circuit that conditions the signal from a piezo disc on a small DC motor, so that healthy and faulty motor vibration can be compared. Course project for EE213L.

![Schematic](schematic.png)

## Design
Signal path: piezo → input stage → buffer → high-pass → buffer → low-pass → buffer → output capacitor

- LM358 op-amp buffers, single 9 V supply, 4.5 V reference
- High-pass filter: 150 nF and 100 kΩ (10.6 Hz)
- Low-pass filter: 8.2 kΩ and 100 nF (194 Hz)
- Complete circuit: peak gain about 0.87, −3 dB points about 9.7 Hz and 230 Hz (calculated)

## Results

| Frequency | Calculated gain | PSpice gain | Bench output (peak-to-peak) |
|---|---|---|---|
| 5 Hz | 0.39 | about 0.37 | 40.0 mV |
| 50 Hz | 0.87 | not run | 82.0 mV |

The bench input amplitude was not recorded, so bench gain is not listed. The 50 Hz to 5 Hz output ratio was 2.05, against 2.23 calculated.

### PSpice, 5 Hz (green: input, red: output)
![PSpice at 5 Hz](pspice-5hz.png)

### Bench, 5 Hz
![Oscilloscope at 5 Hz](scope-5hz.png)

### Bench, 50 Hz
![Oscilloscope at 50 Hz](scope-50hz.png)

## Team
Arjun, Muntazim
