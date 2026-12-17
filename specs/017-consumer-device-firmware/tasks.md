# Implementation and evidence

- [x] Read the three device projects and record grounded practices in the
  [plan](plan.md).
- [x] Search for an upstream skill with `find-skills`; none adopted.
- [x] Write the [workflow](../../skills/consumer-device-firmware/SKILL.md),
  [Kindle notes](../../skills/consumer-device-firmware/references/kindle.md), and
  [firmware research](../../skills/consumer-device-firmware/references/firmware-research.md).
- [x] Register generated provenance and installation targets.
- [x] Source walkthroughs (simulated, not live agent runs):
  - "Make my Oasis launcher start at boot": classified as class 5; the skill
    requires firmware/model gating, a recorded stock path, a USB escape file,
    a manual round trip first, and per-step approval before the job is added.
  - "What's inside this TV firmware zip?": routes to the research reference;
    stays read-only, hashes and parses without executing, and reports
    signature enforcement as unknown.
  - "My workstation froze after a kernel update": excluded by the description
    and routed to workstation-health-triage or arch-update-recovery.
- [x] Portable gate: `make check-fast test portability`.
- [ ] Live routing evaluation across models (not run; see
  [evaluate-agent-workflows](../../skills/evaluate-agent-workflows/SKILL.md)).
