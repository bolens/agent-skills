# Implementation plan

The skill is grounded in two printer backup repositories: a cartesian Ender-3 V3 SE
and a CoreXY K1 Max. Both use Creality vendor Klipper, Moonraker, GuppyScreen,
Creality Helper Script symlinks, and the Helper Script's Git Backup auto-commits.
Their recovery audits record the failure modes the skill warns about. A
"factory" snapshot there describes a different printer. Imported CoreXY belt and
K1 macros are present on the cartesian machine. Some macros reference parameters
or helpers that are not defined.

Upstream search (2026-12-17) found santiagomoneta/3d-printing-skills
`klipper-manager` and diegosouzapw `klipper`. Neither was forked. klipper-manager
uploads config and restarts firmware by default, with no backup and no
confirmation. It claims MIT only in its README, has no Creality or backup-repo
coverage, and had no commits after 2026-03-16. The diegosouzapw skill only monitors
and controls prints. The new skill is locally authored.

SKILL.md holds the authority ladder, identification, backup, comparison, and edit
rules. Calibration and restore detail live in conditional references. No helper
script is added. Comparison reuses managed-config-drift's read-only tree comparison.
