---
name: klipper-printer-config
description: Maintain Klipper and Creality-Klipper 3D printer configuration repositories, including live-versus-backup comparison, printer.cfg and macro edits, PID, input shaper, Z-offset, bed mesh evidence, and restores. Do not use for slicing, Marlin builds, or generic Linux.
---

# Klipper printer configuration

Treat a printer configuration repository as recovery evidence for one physical
machine. Static review is the default. A wrong value can crash a toolhead, overheat
a heater, or disable a safety check, and a repository check cannot prove otherwise.

## Authority ladder

Climb only as far as the user's request authorizes, and say which rung each step uses:

1. Read the repository, its history, and tracked snapshots.
2. Read live files from the printer into a scratch directory without writing to it.
3. Write configuration to the printer after preserving its current files.
4. Restart Klipper or its firmware, which can abort a running print.
5. Home, heat, move, probe, run calibration, or run `SAVE_CONFIG`.
6. Flash an MCU, install vendor firmware, root, or reinstall helper scripts.

Rungs 3 and up need explicit authorization for that action and a rollback plan
stated first. Rungs 5 and 6 also need an operator present at the machine.
Never start a physical action to produce validation evidence. Do not connect to a
printer that is printing. Ask for its state when you cannot read it.

## Identify the machine first

Read the repository's `AGENTS.md`, constitution, and recovery audits before editing.
Then establish:

- **Identity:** header comments in `printer.cfg` (model, bed size, firmware and MCU
  versions) and `[printer] kinematics`. A cartesian printer and a CoreXY printer do not
  share motion, homing, belt, or shaper assumptions.
- **Active include chain:** `[include ...]` lines in order, including globs such as
  `GuppyScreen/*.cfg`. Later definitions override earlier ones and same-named sections
  merge. Files outside the chain, such as `factory_printer.cfg`, hidden `.printer.cfg`,
  dated `printer-YYYYMMDD_HHMMSS.cfg` files and `*.bkp`, are snapshots and do not
  configure the printer.
- **External dependencies:** symlinks into helper installs such as
  `/usr/data/helper-script/...` are printer-side code the repository does not contain.
  List them without following them, and report macros they define as unresolved.
- **Producing firmware:** Creality ships a vendor Klipper fork with sections and
  commands, such as `[prtouch_v2]` and vendor calibration macros, that mainline
  Klipper does not define. Check a key against that firmware's version, not only the
  mainline Config Reference.

A file named "factory" may describe a different printer or board. Imported macro
packs can carry another printer's assumptions. Verify each source against the identity
before you reuse it.

## Back up and compare

Prefer the printer's own Git backup history (for example, Helper Script "Git Backup"
auto-commits) when it is current. Otherwise copy the live config directory into a
new scratch directory over a read-only path such as Moonraker
`GET /server/files/config/<path>` or `scp`. Exclude the Moonraker database, logs,
gcode, timelapse, and credentials. Do not unpack retained `backup_*.tar.gz` archives
for routine work.

Use [managed-config-drift](../managed-config-drift/SKILL.md) to compare the live
copy with the repository and classify the differences. Its comparison helper is read-only. Here, the
`#*#` `SAVE_CONFIG` block is expected calibration drift, not an unmanaged edit. A new
dated `printer-*.cfg` is a pre-save snapshot that Klipper wrote. Run
[sensitive-info-audit](../sensitive-info-audit/SKILL.md) before committing newly captured files.
`moonraker.conf` and companion configs can contain trusted networks, endpoints, and
tokens.

## Edit safely

- Edit above the `SAVE_CONFIG` block. Values in that block (`z_offset`, mesh, shaper,
  PID) belong to the machine and change through calibration and `SAVE_CONFIG`. If
  an option also exists above the block in an included file, Klipper can refuse to
  save. Delete the stale value from one place only.
- Treat pins, `rotation_distance`, endstops, `position_min`/`position_max`, homing
  overrides, probe offsets, `max_temp`, `min_temp`, `verify_heater`, thermistor types,
  and driver currents as hardware-safety boundaries. Change one at a time, giving the
  previous value and the reason.
- For a macro, check that every macro it calls is defined in the chain or in a listed
  external file, that `params.X` names match the callers, and that Jinja variables are
  set on every branch. Check that units and relative/absolute modes are restored.
- Run the repository's own checks. Parse files structurally and keep interpolation
  disabled, because `{...}` is Jinja. Report full configuration loading by the
  producing firmware as unverified unless it actually ran.

## Calibration and restore

For PID, input shaper, Z-offset, or bed mesh work, read
[calibration evidence](references/calibration.md). For applying a snapshot or recovering
a printer that will not start, read [restore and recovery](references/restore.md).
Use [backup-restore-verification](../backup-restore-verification/SKILL.md) for a
broader restore-readiness audit.

## Report

State the machine identity and include chain inspected, the files changed and the
previous values, and the rung of the authority ladder reached. Then give the static
checks that ran and the hardware checks that remain, in order, for the operator.
