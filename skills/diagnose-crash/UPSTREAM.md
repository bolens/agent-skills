# Upstream

This skill is maintained here as a **hard fork**.

Original project: [https://github.com/basecamp/omarchy](https://github.com/basecamp/omarchy)

Tracked branch: `quattro`

Original path: `default/agents/skills/diagnose-crash`

Last audited reference: `d3d23fdddef846ebb98b52122a6ece66211c0daf`

Upstream license: [MIT](LICENSE)

License source: [LICENSE](https://github.com/basecamp/omarchy/blob/d3d23fdddef846ebb98b52122a6ece66211c0daf/LICENSE)

Local changes to retain:
- Route cross-subsystem failures through workstation-health-triage.
- Verify systemd-coredump and distribution identity; require matching build symbols and offer Omarchy notification muting only where its watcher is installed and relevant.
- Keep a distro-generic description that defers Omarchy crash notifications to Omarchy's installed omarchy-diagnose-crash skill.

Updates are audited and merged manually. This fork does not track or represent upstream releases.

See [`../../PROVENANCE.json`](../../PROVENANCE.json) for the machine-readable record.
