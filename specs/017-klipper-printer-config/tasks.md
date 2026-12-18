# Implementation and evidence

- [x] Read both printer backup repositories, including READMEs, docs, recovery audits, include
  chains, snapshots, symlinks, and history, without modifying them.
- [x] Assess upstream candidates and record the decision in the [plan](plan.md).
- [x] Write the [workflow](../../skills/klipper-printer-config/SKILL.md),
  [calibration evidence](../../skills/klipper-printer-config/references/calibration.md),
  and [restore](../../skills/klipper-printer-config/references/restore.md) references.
- [x] Regenerate provenance and install targets. Add the README route, the CHANGELOG
  entry, and the managed-config-drift handoff.
- [x] Source walkthrough for routing. "Adopt the new K1 Max shaper results and commit
  them" and "restore last month's Ender config" select this skill. "Tune retraction in
  OrcaSlicer" and "fix a dangling symlink in ~/.config" do not. No live model
  evaluation was run.
- [x] `make check-fast test portability` passes. No printer was contacted.
