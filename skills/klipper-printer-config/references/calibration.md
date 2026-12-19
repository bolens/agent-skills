# Calibration evidence

Calibration is a physical operation (rung 5). An agent may prepare commands, review
results, and commit evidence. The operator runs the commands at the machine, unless
they have explicitly asked the agent to send them and are standing at the printer.

## Record with every result

- Machine identity, firmware version, and the commit the printer was running.
- Conditions: nozzle and bed temperatures, nozzle size, build plate, enclosure state,
  and any hardware changed since the last calibration.
- The previous value, the new value, and the command or macro that produced it.
- Raw output when it exists, such as a shaper CSV or PNG, `klippy.log` lines, or a
  mesh dump. Do not keep only a summary.

Commit the evidence with the configuration change that adopts it. A plotting
script's estimate is evidence for one capture, not proof that a setting is safe.

## Procedures

**PID.** Run mainline `PID_CALIBRATE HEATER=<heater> TARGET=<temp>` or a vendor wrapper
such as `BEDPID` at the temperature you normally print at, with part cooling set as it is
during printing. Use `SAVE_CONFIG` to adopt the result. Watch for a thermal runaway
or a `verify_heater` error during the run. Those errors mean a hardware fault, not a
tuning problem.

**Input shaper.** Confirm `[adxl345]` or another accelerometer, `axes_map`, and the
`[resonance_tester]` `probe_points` against the machine's geometry. Run
`SHAPER_CALIBRATE`, a vendor macro, or a screen helper (for example GuppyScreen
`GUPPY_SHAPERS`), keep the graphs, and record the selected shaper type, its frequency,
and the suggested maximum acceleration for each axis. Belt comparison on A/B half-axes
applies only to CoreXY. Do not run an imported CoreXY belt macro on a cartesian
printer. A sustained excitation macro shakes the frame and needs an operator present.

**Z-offset.** Identify the probe first, for example BLTouch, Creality `prtouch` strain
gauge, or a nozzle-contact probe. Each one stores its offset in a different place:
`[bltouch] z_offset`, a vendor probe section, or a helper's variables file such as
`save-zoffset`. Adjust in small steps during a first-layer test. Report where the
value is stored and whether a later `SAVE_CONFIG` overwrites a helper's value.

**Bed mesh.** Record the mesh bounds, point counts, algorithm, and profile name, such
as `default` or `adaptive`. Adaptive meshing helpers like KAMP have their own settings
file. A large change in mesh range after a restore points to a mechanical problem or
a wrong Z-offset, and the configuration is not the place to fix it.

## Review a proposed value

Compare the value with the history in the repository's dated snapshots and Git log.
Then check it against the configured limits, such as `max_accel` against the shaper's
suggested acceleration and mesh bounds against `position_min`/`position_max` minus the
probe offsets. Flag an outlier. Do not average it away.
