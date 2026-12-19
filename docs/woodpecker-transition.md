# Woodpecker CI

All validation for this repository runs in Woodpecker. The transition from
GitHub Actions finished on 2026-12-17; earlier rollout notes, the hosted
native-status handoff and its evidence remain in Git history before that date.

## CI organization

The [shared purpose phases](https://github.com/bolens/.github/blob/main/docs/woodpecker-transition.md#ci-organization)
index the commands below. Isolated local checkouts use the portable Make gate;
`make check` additionally verifies installed links from the canonical checkout.

| Phase | Check group / canonical local command | Native workflow / step |
| --- | --- | --- |
| `validate` | Metadata, provenance, managed files and syntax: `make check-fast`; portability: `make portability` | `portable` / `verify` |
| `validate` | Source and workflow policy, Spec Kit integrity: `bash scripts/ci/check-policy.sh` | `repository` / `source-and-workflow-policy` |
| `test` | Portable contracts: `make test`; client loaders: `make test-client-loaders` | `portable` / `verify` |
| `test` | Full Archify harness: `make test-archify` with Node 26 and `ARCHIFY_CHROME` | `archify` / `verify`, after `portable` |
| `test` | WebM/site integration: `make test-archify ARCHIFY_TEST_ARGS=--browser` | `archify` / `browser-integration` |
| `test` | Development environment: `devenv test`; devcontainer image build | `devenv` / `devenv-test`, `devcontainer-image` |
| `test` | macOS installation: `make test-installation` | `macos` / `installation` on mac01 |
| `audit` | Upstream refs: `python3 scripts/audit-upstreams.py --check` | `upstream-audit` / `audit` |

The weekly `weekly` cron runs `portable`, `archify`, `devenv`, `macos` and
`upstream-audit` on `main`.

## Retained GitHub automation

- Dependabot opens dependency PRs.
- `spec-kit.yml` runs the scheduled/manual Spec Kit updater, which needs GitHub
  write access to open PRs, plus manual read-only validation.
- `auto-assign.yml` assigns the maintainer on issue and PR events.

None of these are required status checks.

## Remaining boundaries

- macOS `devenv test` parity waits for Nix on mac01, as in the other fleet
  repositories. The Linux `devenv test` and a dry-run devcontainer build still run.
- The devcontainer image is built but not run; its smoke check
  (`.devcontainer/smoke.sh`) runs only in local container use.
- Image and direct tool pins need reviewed updates; Dependabot does not update
  Woodpecker YAML image references.
