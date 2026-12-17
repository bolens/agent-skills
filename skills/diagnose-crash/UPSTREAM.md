# Upstream

This skill is maintained here as a **hard fork**.

Original project: [https://github.com/omacom/omarchy](https://github.com/omacom/omarchy)

Tracked branch: `quattro`

Original path: `default/agents/skills/omarchy-diagnose-crash`

Last audited reference: `30694528d22ddc208be02c415ebd46fa92e79996`

Upstream license: [MIT](LICENSE)

License source: [LICENSE](https://github.com/omacom/omarchy/blob/30694528d22ddc208be02c415ebd46fa92e79996/LICENSE)

Local changes to retain:
- Route cross-subsystem failures through workstation-health-triage.
- Verify systemd-coredump and distribution identity; require matching build symbols and offer Omarchy notification muting only where its watcher is installed and relevant.
- Scope the description to hosts without Omarchy and route Omarchy crashes and notifications to omarchy-diagnose-crash.

Updates are audited and merged manually. This fork does not track or represent upstream releases.

See [`../../PROVENANCE.json`](../../PROVENANCE.json) for the machine-readable record.
