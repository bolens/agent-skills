# Klipper printer configuration

## Contract

Use the skill to maintain Git-backed configuration repositories for Klipper and
Creality vendor-Klipper printers. It covers live-versus-backup comparison, edits
to `printer.cfg` and macros, PID, input shaper, Z-offset, and bed mesh evidence,
and staged restores. It excludes slicer profiles, Marlin builds, and generic
Linux configuration. Ownership mapping and drift classification stay with
managed-config-drift. Proving restore readiness in general stays with
backup-restore-verification.

## Acceptance

- Register a discoverable locally authored skill with a narrow description and
  generated provenance and install targets.
- Define an authority ladder that separates repository reads, read-only live
  capture, writes, restarts, physical actions, and firmware flashing. Writes and
  physical actions require explicit authorization and a rollback.
- Ground machine identification in the observed backup repositories: header
  identity, kinematics, include chains, dated and factory-named snapshots,
  external helper symlinks, vendor sections, and the `SAVE_CONFIG` block.
- Route drift comparison to managed-config-drift and accept the reverse handoff.
- Pass `make check-fast test portability`.
