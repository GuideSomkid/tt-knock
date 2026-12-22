## How it works

A door that listens for the knock 1-0-1. On every rising clock edge the design samples `ui_in[0]` and moves a four-state machine. After 1, 0, 1 in a row, `uo_out[0]` (open) goes high for one clock. Knocks may overlap, so 1-0-1-0-1 opens the door twice.

`uo_out[7:4]` is a 4-bit counter of how many times the door has opened. It wraps from 15 to 0. Holding `rst_n` low for one clock edge clears the state machine and the counter.

## How to test

1. Hold `rst_n` low for at least one clock, then release it.
2. Put 1, 0, 1 on `ui_in[0]`, one value per clock.
3. `uo_out[0]` goes high and `uo_out[7:4]` reads 1.

With push buttons, drive the clock by hand so that each press of the clock is one knock.

## External hardware

None.
