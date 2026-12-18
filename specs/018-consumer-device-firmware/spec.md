# Consumer device firmware

## Contract

Add a locally authored skill for building, deploying, and testing software on
jailbroken or modded consumer devices, starting with Kindles, and for read-only
analysis of vendor firmware. The main risk is an unrecoverable device, so the
skill gates actions by risk class and requires explicit, per-step approval for
persistent, boot, recovery, and firmware writes.

Workstation, server, and router administration, host backups, release packaging,
and publication audits keep their existing owners. Microcontroller boards that
are flashed as development targets are out of scope.

## Acceptance

- Exact model, firmware, and ABI gating is required in the code that acts.
- The stock boot path and the owner's recovery route are recorded before
  startup changes and preserved by opt-in, pausable, removable startup.
- Replaced files are backed up with digests before writes and verified after.
- Rollout proceeds host, copy-only, manual launch, persistent install, then
  startup, with evidence at each stage.
- Firmware research stays read-only: provenance, hashes, bounded parsing,
  validated scanner hits, and cautious interpretation of entropy and signatures.
- Unverified flash, partition, bootloader, or recovery writes are never run
  without explicit user authorization for that step.
- Claims are labeled host-tested, emulated, or observed on a named device.
- Walkthroughs cover an invoking Kindle task, a firmware-research task, and a
  nearby workstation task that routes elsewhere.

No helper script, runtime dependency, or upstream import is added.
