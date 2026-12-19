# Upstream

This skill is maintained here as a **hard fork**.

Original project: [https://github.com/omacom/omarchy](https://github.com/omacom/omarchy)

Tracked branch: `quattro`

Original path: `default/agents/skills/omarchy-diagnose-crash`

Last audited reference: `55b6d956f026d864a6781c9beb9ad25cecf51be4`

Upstream license: [MIT](LICENSE)

License source: [LICENSE](https://github.com/omacom/omarchy/blob/55b6d956f026d864a6781c9beb9ad25cecf51be4/LICENSE)

Local changes to retain:
- Route cross-subsystem failures through workstation-health-triage.
- Verify systemd-coredump and distribution identity; require matching build symbols and offer Omarchy notification muting only where its watcher is installed and relevant.
- Keep the diagnose-crash name and a concise distro-generic description that defers Omarchy crash notifications to Omarchy's installed omarchy-diagnose-crash skill; point non-Omarchy crashes at their owning upstream project.

Updates are audited and merged manually. This fork does not track or represent upstream releases.

See [`../../PROVENANCE.json`](../../PROVENANCE.json) for the machine-readable record.
