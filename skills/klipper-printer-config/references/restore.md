# Restore and recovery

## What can and cannot brick the printer

A Klipper configuration error stops Klipper with a config error and leaves Moonraker
and the web or touch interface running, so it is recoverable. Restore the previous
file and restart Klipper. A firmware update that changes the board or MCU firmware
can leave the printer unusable. This includes flashing a vendor OTA package, building
or flashing an MCU image, rooting, and reinstalling helper scripts. These steps sit on
rung 6. Do not treat any of them as a configuration restore. A vendor firmware update
can also replace config files or remove helper installs. Capture a backup before the
update and compare against it afterwards.

## Select the source

1. Choose a reviewed commit, not a dated snapshot picked by file name. Confirm the
   commit matches the machine identity, board, kinematics, and producing firmware.
2. Resolve its include chain. Every included file and helper symlink target must exist
   on the printer, or Klipper will fail to start.
3. Choose which machine-written calibration to keep. Restoring an old `SAVE_CONFIG`
   block brings back old Z-offset, mesh, and shaper values. If the hardware has
   changed since then, keep the live block and restore only the content above it.
4. Restore configuration files only. Do not restore the Moonraker database, history,
   or credentials unless the user names them.

## Apply (rungs 3 and 4, authorized)

1. Confirm the printer is idle and heaters are off.
2. Copy the current live config directory to a timestamped location on the printer,
   or capture it into the repository first. Do not overwrite the only copy.
3. Write the selected files, then restart Klipper or its firmware. Read `klippy.log` or
   the interface error for config errors before any motion.
4. When it fails, restore the preserved copy and restart. Report the error text.

## Operator verification sequence

Hand this sequence to the operator. Do not run it as part of the restore:

1. Temperatures read sensibly at room temperature, and each heater reaches a low target
   without runaway errors.
2. `QUERY_ENDSTOPS` and probe status match the physical state.
3. Home each axis separately, keeping a hand on power or the emergency stop.
   Sensorless homing and vendor homing overrides need extra care.
4. Probe, then set or confirm the Z-offset with a paper test or first-layer test.
5. Load the mesh profile, check the active shaper values, then run a small test print.

Record which steps the operator completed. Report steps that were not completed as
pending, not as passed.
