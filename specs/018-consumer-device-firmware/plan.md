# Implementation plan

Add `skills/consumer-device-firmware` with a short `SKILL.md` and two
conditional references: Kindle specifics and firmware research. Register it
through generated provenance and install targets as a local original.

The procedure is grounded in three of the owner's device projects, read without
changes on 2026-12-17: a Kindle Oasis 2 shell (firmware gating, guarded opt-in
startup, crash pause, USB-only escape file, PC and on-device rollback with
digest verification, native preflight reports), a soft-float KPM port of a
Kindle jailbreak manager (ABI-specific package identity, QEMU self-tests with a
stated hardware boundary, runtime input-device enumeration), and a TV firmware
study (archive provenance and hashes, bounded container parsing, entropy and
signature caveats, exact non-persistent firewall exceptions, digest-pinned
temporary capture binary with strict host keys). Device identifiers, addresses,
and hostnames from those projects are not copied into the skill.

## Upstream search

`find-skills` review on 2026-12-17 found no suitable fork source:

| Candidate | Verdict |
| --- | --- |
| `sickn33/antigravity-awesome-skills` `firmware-analyst` | Offensive assessment; references unbundled scripts and privileged dumps |
| `jordi-murgo/reversing-skills` `firmware-pentest` | Useful hard rules, but scoped to authorized pentests and attack surfaces |
| `luckiday/vibe-hardware` `vibe-firmware` | Microcontroller product firmware (ESP-IDF), not modded consumer devices |
| `2nth-ai/skills` `iot/firmware` | MCU selection and RTOS guidance; no license recorded |

None covers preserving a consumer device's stock boot path or staged opt-in
rollout, so the skill is authored locally.

## Constitution checks

- Narrow description with explicit exclusions and handoffs to existing owners.
- Authority boundaries are explicit and do not widen with prior approvals.
- No executable helper, so no runtime or OS boundary beyond the documented
  Kindle and Linux device assumptions.
