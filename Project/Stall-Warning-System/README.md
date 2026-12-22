# FPGA-Based Aircraft Stall Warning System

A Digital Logic Design project on the Basys 3 FPGA board. It monitors flight conditions and raises a stall warning on a VGA display and LEDs.

## System
Arduino angle-of-attack (AoA) input → synchroniser and debouncer → pulse-width decoder → Moore FSM (6 states) → VGA and LEDs

## Inputs
- 100 MHz clock and reset button
- Speed sensor and flap toggle
- Ascend and descend pulse signals from the Arduino
- Sensor valid switches

## FSM
States: IDLE, FAULT, MONITOR_CRUISE, MONITOR_ASCEND, MONITOR_DESCEND, WARN

- Invalid sensors lead to FAULT
- High AoA or low speed leads to WARN
- Normal conditions lead to the monitoring states

![State diagram](state-diagram.png)

## LEDs
| LED | Meaning |
|---|---|
| LED0 | Stall warning |
| LED1 | Cruise |
| LED2 | Ascend |
| LED3 | Descend |

## Team
Hatim, Muntazeem, Saad, Rushan
